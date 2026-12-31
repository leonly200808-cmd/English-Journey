from datetime import datetime, timezone
import ipaddress
import threading
import time
import uuid
from urllib.parse import urlsplit

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from pydantic import BaseModel, Field

from . import storage
from . import learning
from . import diagnostic
from . import learning_plan
from . import vocabulary
from . import skill_practice
from .dependencies import bearer_token, current_user, require_super_admin
from .schemas import ChangePasswordInput, CreateUserInput, LoginInput, RegisterInput, UserOutput
from .security import hash_password, verify_password
from .logging_config import configure_logging

app = FastAPI(title="English Journey API", version="0.3.0")
logger = configure_logging()

# Lightweight single-process protection for the local development server.
_LOGIN_WINDOW_SECONDS = 15 * 60
_LOGIN_MAX_FAILURES = 8
_LOGIN_FAILURES: dict[str, list[float]] = {}
_LOGIN_FAILURES_LOCK = threading.Lock()


def _login_client_key(request: Request, username: str) -> str:
    # Scope lockouts to the account as well as the direct peer. A mistyped
    # username must not lock every account on the same Mac or Wi-Fi network.
    client_host = request.client.host if request.client else "unknown"
    return f"{client_host}:{username.strip().casefold()}"


def _login_is_limited(client_key: str, now: float | None = None) -> bool:
    current = time.monotonic() if now is None else now
    with _LOGIN_FAILURES_LOCK:
        recent = [stamp for stamp in _LOGIN_FAILURES.get(client_key, []) if current - stamp < _LOGIN_WINDOW_SECONDS]
        if recent:
            _LOGIN_FAILURES[client_key] = recent
        else:
            _LOGIN_FAILURES.pop(client_key, None)
        return len(recent) >= _LOGIN_MAX_FAILURES


def _record_login_failure(client_key: str, now: float | None = None) -> None:
    current = time.monotonic() if now is None else now
    with _LOGIN_FAILURES_LOCK:
        # Bound memory if requests arrive from many distinct peers.
        if client_key not in _LOGIN_FAILURES and len(_LOGIN_FAILURES) >= 1024:
            oldest_key = min(_LOGIN_FAILURES, key=lambda key: max(_LOGIN_FAILURES[key], default=current))
            _LOGIN_FAILURES.pop(oldest_key, None)
        recent = [stamp for stamp in _LOGIN_FAILURES.get(client_key, []) if current - stamp < _LOGIN_WINDOW_SECONDS]
        recent.append(current)
        _LOGIN_FAILURES[client_key] = recent


def _clear_login_failures(client_key: str) -> None:
    with _LOGIN_FAILURES_LOCK:
        _LOGIN_FAILURES.pop(client_key, None)


@app.middleware("http")
async def request_logging(request: Request, call_next):
    request_id = uuid.uuid4().hex
    started = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception as exc:
        duration_ms = round((time.perf_counter() - started) * 1000)
        logger.error(
            "request_failed request_id=%s method=%s path=%s status=500 duration_ms=%s error_type=%s",
            request_id, request.method, request.url.path, duration_ms, type(exc).__name__,
        )
        raise
    duration_ms = round((time.perf_counter() - started) * 1000)
    logger.info(
        "request_completed request_id=%s method=%s path=%s status=%s duration_ms=%s",
        request_id, request.method, request.url.path, response.status_code, duration_ms,
    )
    response.headers["X-Request-ID"] = request_id
    return response


@app.get("/api/health")
def health():
    try:
        users = storage.list_users()
    except (OSError, RuntimeError, KeyError, TypeError) as exc:
        logger.error("health_check_failed component=account_store error_type=%s", type(exc).__name__)
        raise HTTPException(
            status_code=503,
            detail="服务已启动，但账号数据文件暂时无法读取；没有执行账号或密码修改。",
        )
    result = {
        "status": "ok",
        "app": "English Journey",
        "api_version": app.version,
        "api_fingerprint": "english-journey-api-0.3.1-auth-recovery-v2",
        "required_routes": ["/api/auth/setup-status", "/api/auth/bootstrap", "/api/auth/register", "/api/auth/login", "/api/auth/me", "/api/auth/logout", "/api/auth/change-password", "/_local/account-store"],
        "persistence": "json-file-development-store",
        "account_store": "ready",
        "account_store_fingerprint": storage.store_path_fingerprint(),
        "owner_initialized": any(user["username"].casefold() == "leon" for user in users),
    }
    return result


@app.get("/_local/account-store")
def local_account_store(request: Request):
    # This endpoint is deliberately outside Vite's /api proxy and loopback-only.
    if not request.client or not _is_loopback_host(request.client.host):
        raise HTTPException(status_code=403, detail="仅允许本机读取账号存储位置。")
    return {
        "account_store_path": storage.store_path(),
        "account_store_fingerprint": storage.store_path_fingerprint(),
    }


class BootstrapOwnerInput(BaseModel):
    password: str = Field(min_length=10, max_length=128)
    confirmation: str = Field(min_length=10, max_length=128)


@app.get("/api/auth/setup-status")
def setup_status():
    return {"setup_required": storage.find_user("Leon") is None}


def _is_loopback_host(host: str | None) -> bool:
    if not host:
        return False
    normalized = host.casefold().rstrip(".")
    if normalized == "localhost":
        return True
    try:
        return ipaddress.ip_address(normalized).is_loopback
    except ValueError:
        return False


@app.post("/api/auth/bootstrap")
def bootstrap_owner(payload: BootstrapOwnerInput, request: Request):
    client_host = request.client.host if request.client else None
    try:
        host_header = urlsplit(f"//{request.headers.get('host', '')}").hostname
        origin = request.headers.get("origin")
        origin_parts = urlsplit(origin) if origin else None
        origin_host = origin_parts.hostname if origin_parts else None
        origin_scheme = origin_parts.scheme if origin_parts else None
    except ValueError:
        raise HTTPException(status_code=403, detail="首次初始化只能在运行 English Journey 的 Mac 本机浏览器完成。")
    client_is_local = _is_loopback_host(client_host)
    host_is_local = _is_loopback_host(host_header)
    origin_is_local = _is_loopback_host(origin_host) and origin_scheme in {"http", "https"}
    if not client_is_local or not host_is_local or not origin_is_local:
        raise HTTPException(status_code=403, detail="首次初始化只能在运行 English Journey 的 Mac 本机浏览器完成。")
    if payload.password != payload.confirmation:
        raise HTTPException(status_code=422, detail="两次输入的密码不一致")
    try:
        user = storage.create_owner_once(hash_password(payload.password))
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    token = storage.create_session(user["id"])
    return {"access_token": token, "token_type": "bearer", "user": UserOutput.model_validate(storage.get_user(user["id"]))}


@app.post("/api/auth/register", response_model=UserOutput, status_code=201)
def register(payload: RegisterInput):
    try:
        return storage.register_learner(payload.username, hash_password(payload.password))
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    except (OSError, RuntimeError, KeyError, TypeError) as exc:
        logger.error("auth_storage_unavailable operation=register error_type=%s", type(exc).__name__)
        raise HTTPException(
            status_code=503,
            detail="账号数据暂时无法保存。现有账号数据没有被重置，请检查服务日志后再试。",
        )


@app.post("/api/auth/login")
def login(payload: LoginInput, request: Request):
    client_key = _login_client_key(request, payload.username)
    if _login_is_limited(client_key):
        raise HTTPException(status_code=429, detail="登录尝试次数过多，请 15 分钟后再试。")
    try:
        user = storage.find_user(payload.username)
        if not user or not user["is_active"] or not verify_password(payload.password, user["password_hash"]):
            _record_login_failure(client_key)
            raise HTTPException(status_code=401, detail="用户名或密码不正确")
        token = storage.create_session(user["id"])
    except HTTPException:
        raise
    except (OSError, RuntimeError, KeyError, TypeError) as exc:
        logger.error("auth_storage_unavailable operation=login error_type=%s", type(exc).__name__)
        raise HTTPException(
            status_code=503,
            detail="账号数据暂时无法读取或创建登录会话。没有重置密码，请检查服务日志后再试。",
        )
    _clear_login_failures(client_key)
    return {"access_token": token, "token_type": "bearer", "user": UserOutput.model_validate(user)}


@app.get("/api/auth/me", response_model=UserOutput)
def me(user=Depends(current_user)):
    return user


@app.post("/api/auth/logout")
def logout(token: str = Depends(bearer_token)):
    storage.revoke_token(token)
    return {"ok": True}


@app.post("/api/auth/change-password")
def change_password(payload: ChangePasswordInput, user=Depends(current_user)):
    full_user = storage.get_user(user["id"])
    if not full_user or not verify_password(payload.current_password, full_user["password_hash"]):
        raise HTTPException(status_code=400, detail="当前密码不正确")
    storage.update_user(user["id"], password_hash=hash_password(payload.new_password))
    storage.revoke_user_sessions(user["id"])
    return {"ok": True, "message": "密码已修改，请重新登录"}


@app.get("/api/admin/users", response_model=list[UserOutput])
def list_users(_admin=Depends(require_super_admin)):
    return storage.list_users()


@app.post("/api/admin/users", response_model=UserOutput)
def create_user(payload: CreateUserInput, _admin=Depends(require_super_admin)):
    if payload.username.casefold() == "leon":
        raise HTTPException(status_code=400, detail="Leon 是系统最高管理员保留账号")
    if storage.find_user(payload.username):
        raise HTTPException(status_code=409, detail="用户名已存在")
    user = storage.save_user({"username": payload.username, "password_hash": hash_password(payload.password), "role": payload.role, "is_active": True})
    return user


@app.patch("/api/admin/users/{user_id}/role", response_model=UserOutput)
def set_user_role(user_id: int, role: str, _admin=Depends(require_super_admin)):
    if role not in {"learner", "admin"}:
        raise HTTPException(status_code=400, detail="只能设置为管理员或学习者，最高管理员身份不可转授")
    target = storage.get_user(user_id)
    if target is None:
        raise HTTPException(status_code=404, detail="账号不存在")
    if target["username"].casefold() == "leon" or target["role"] == "super_admin":
        raise HTTPException(status_code=400, detail="Leon 的最高管理员身份不可修改")
    return storage.update_user(user_id, role=role)


@app.patch("/api/admin/users/{user_id}/status", response_model=UserOutput)
def set_user_status(user_id: int, active: bool, _admin=Depends(require_super_admin)):
    target = storage.get_user(user_id)
    if target is None:
        raise HTTPException(status_code=404, detail="账号不存在")
    if target["username"].casefold() == "leon" or target["role"] == "super_admin":
        raise HTTPException(status_code=400, detail="不能停用最高管理员")
    result = storage.update_user(user_id, is_active=active)
    if not active:
        storage.revoke_user_sessions(user_id)
    return result


class TaskSubmission(BaseModel):
    answer: str = Field(min_length=1, max_length=200)


class VocabularyLookupInput(BaseModel):
    word: str = Field(min_length=1, max_length=80)
    context: str = Field(default="", max_length=500)


class ProfilePreferencesInput(BaseModel):
    daily_goal_minutes: int | None = Field(default=None, ge=15, le=180)


class StoryIdentityInput(BaseModel):
    gender: str = Field(pattern="^(male|female)$")
    confirmed: bool


class SkillPracticeSubmission(BaseModel):
    item_id: str = Field(min_length=1, max_length=80)
    answer: str = Field(min_length=1, max_length=500)


@app.post("/api/learning/words/lookup")
def lookup_vocabulary(payload: VocabularyLookupInput, user=Depends(current_user)):
    try:
        definition = vocabulary.lookup(payload.word)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    record = storage.append_vocabulary_lookup(user["id"], definition["word"], payload.context)
    return {
        **definition,
        "lookup_count": record["lookup_count"],
        "is_mastered": False,
        "added_to_review": True,
    }


@app.get("/api/learning/review")
def vocabulary_review(user=Depends(current_user)):
    records = storage.list_vocabulary_lookups(user["id"])
    grouped: dict[str, dict] = {}
    for item in records:
        current = grouped.setdefault(item["word"], {
            **vocabulary.lookup(item["word"]),
            "lookup_count": 0,
            "contexts": [],
            "is_mastered": False,
        })
        current["lookup_count"] += 1
        if item["context"] and item["context"] not in current["contexts"]:
            current["contexts"].append(item["context"])
    queue = sorted(grouped.values(), key=lambda item: (-item["lookup_count"], item["word"]))
    return {"total_words": len(queue), "total_lookups": len(records), "items": queue}


@app.get("/api/learning/diagnostic")
def get_diagnostic(user=Depends(current_user)):
    return diagnostic.public_assessment()


@app.get("/api/learning/diagnostic/result")
def get_diagnostic_result(user=Depends(current_user)):
    return storage.latest_diagnostic_result(user["id"])


@app.post("/api/learning/diagnostic/submit")
def submit_diagnostic(payload: dict[str, str], user=Depends(current_user)):
    try:
        result = diagnostic.evaluate(payload)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    storage.save_diagnostic_result(user["id"], result)
    return result


@app.get("/api/learning/scenarios/today")
def today_scenario(user=Depends(current_user), exclude_scenario_id: str | None = None):
    evidence = storage.list_learning_evidence(user["id"])
    completed_scenarios = {
        scenario_id for scenario_id in {item["scenario_id"] for item in evidence}
        if scenario_id in {scenario["id"] for scenario in learning.SCENARIOS}
        and all(
            any(item["scenario_id"] == scenario_id and item["task_id"] == task["id"] for item in evidence)
            for task in learning.find_scenario(scenario_id)["tasks"]
        )
    }
    available_scenarios = [
        item for item in learning.SCENARIOS
        if item["id"] not in completed_scenarios and item["id"] != exclude_scenario_id
    ]
    if not available_scenarios:
        available_scenarios = [
            item for item in learning.SCENARIOS if item["id"] != exclude_scenario_id
        ] or learning.SCENARIOS
    scenario = available_scenarios[0]
    plan = learning_plan.build_plan(
        storage.latest_diagnostic_result(user["id"]),
        evidence,
    )
    available_skills = {task["skill"] for task in scenario["tasks"]}
    focus = next((item["skill"] for item in plan["priority_skills"] if item["skill"] in available_skills), None)
    tasks = list(scenario["tasks"])
    if focus:
        tasks.sort(key=lambda task: task["skill"] != focus)
    identity = storage.get_user_identity(user["id"])
    protagonist = identity["protagonist"] if identity else "leon"
    return learning.public_scenario({**scenario, "tasks": tasks}, protagonist=protagonist)


@app.post("/api/learning/scenarios/{scenario_id}/tasks/{task_id}/submit")
def submit_learning_task(scenario_id: str, task_id: str, payload: TaskSubmission, user=Depends(current_user)):
    try:
        result = learning.evaluate(scenario_id, task_id, payload.answer)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc).strip("'"))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    record = storage.append_learning_evidence({
        "user_id": user["id"],
        "scenario_id": scenario_id,
        "task_id": task_id,
        "answer": payload.answer,
        "correct": result["correct"],
        "skill": next(task["skill"] for task in learning.find_scenario(scenario_id)["tasks"] if task["id"] == task_id),
        "created_at": datetime.now(timezone.utc).isoformat(),
    })
    identity = storage.get_user_identity(user["id"])
    if identity and identity["protagonist"] == "emma":
        result["feedback_zh"] = learning.swap_character_names(result["feedback_zh"])
    return {**result, "evidence_id": record["id"]}


@app.get("/api/learning/overview")
def learning_overview(user=Depends(current_user)):
    evidence = storage.list_learning_evidence(user["id"])
    completed = {(item["scenario_id"], item["task_id"]) for item in evidence}
    return {
        "completed_tasks": len(completed),
        "correct_tasks": sum(1 for item in evidence if item["correct"]),
        "total_attempts": len(evidence),
        "evidence": evidence,
    }


@app.get("/api/learning/skills")
def get_skill_progress(user=Depends(current_user)):
    diagnostic_result = storage.latest_diagnostic_result(user["id"])
    evidence = storage.list_learning_evidence(user["id"])
    skills = [
        skill_practice.skill_snapshot(skill, diagnostic_result, evidence)
        for skill in skill_practice.SKILLS
    ]
    return {
        "skills": skills,
        "note_zh": "七项能力分别评估；证据不足时显示待评估，不会用单一总等级代替。",
    }


@app.get("/api/learning/practice/{skill}")
def get_focused_practice(skill: str, user=Depends(current_user)):
    if skill not in skill_practice.SKILLS:
        raise HTTPException(status_code=404, detail="不支持的专项能力")
    diagnostic_result = storage.latest_diagnostic_result(user["id"])
    evidence = storage.list_learning_evidence(user["id"])
    snapshot = skill_practice.skill_snapshot(skill, diagnostic_result, evidence)
    return skill_practice.build_practice(skill, snapshot, evidence)


@app.post("/api/learning/practice/{skill}/submit")
def submit_focused_practice(skill: str, payload: SkillPracticeSubmission, user=Depends(current_user)):
    try:
        result = skill_practice.evaluate(skill, payload.item_id, payload.answer)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc).strip("'"))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    record = storage.append_learning_evidence({
        "user_id": user["id"],
        "scenario_id": f"focused-{skill}",
        "task_id": payload.item_id,
        "answer": payload.answer,
        "correct": result["correct"],
        "skill": skill,
        "source": "focused_practice",
        "created_at": datetime.now(timezone.utc).isoformat(),
    })
    diagnostic_result = storage.latest_diagnostic_result(user["id"])
    updated_evidence = storage.list_learning_evidence(user["id"])
    result["evidence_id"] = record["id"]
    result["mastery"] = skill_practice.skill_snapshot(skill, diagnostic_result, updated_evidence)
    result["next_step_zh"] = "回到一个新的故事情境，看看能否自然使用刚练习的内容。"
    return result


@app.get("/api/profile/identity")
def get_profile_identity(user=Depends(current_user)):
    return storage.get_user_identity(user["id"])


@app.put("/api/profile/identity")
def save_profile_identity(payload: StoryIdentityInput, user=Depends(current_user)):
    if not payload.confirmed:
        raise HTTPException(status_code=422, detail="请先完成第二次确认")
    protagonist = "leon" if payload.gender == "male" else "emma"
    companion = "emma" if payload.gender == "male" else "leon"
    identity = {
        "gender": payload.gender,
        "protagonist": protagonist,
        "companion": companion,
        "confirmed_at": datetime.now(timezone.utc).isoformat(),
    }
    try:
        return storage.set_user_identity_once(user["id"], identity)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@app.get("/api/profile/preferences")
def get_profile_preferences(user=Depends(current_user)):
    return storage.get_user_preferences(user["id"])


@app.put("/api/profile/preferences")
def save_profile_preferences(payload: ProfilePreferencesInput, user=Depends(current_user)):
    changes = payload.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=422, detail="请提供需要保存的设置")
    return storage.update_user_preferences(user["id"], **changes)


@app.get("/api/learning/plan")
def get_learning_plan(user=Depends(current_user)):
    preferences = storage.get_user_preferences(user["id"])
    return learning_plan.build_plan(
        storage.latest_diagnostic_result(user["id"]),
        storage.list_learning_evidence(user["id"]),
        goal_minutes=preferences["daily_goal_minutes"],
    )
