from datetime import datetime, timezone
import ipaddress
import time
import uuid

from fastapi import Depends, FastAPI, File, Form, HTTPException, Request, Response, UploadFile
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from . import storage
from . import learning
from . import diagnostic
from . import learning_plan
from . import vocabulary
from . import skill_practice
from . import error_insights
from . import speech_service
from . import local_tts
from .dependencies import current_user
from .auth.router import router as auth_router
from .logging_config import configure_logging

app = FastAPI(title="English Journey API", version="0.4.13")
API_FINGERPRINT = "english-journey-api-0.4.13-adaptive-growth-kokoro-v1-recording-proof-v11-private-listening-audio"
logger = configure_logging()


@app.middleware("http")
async def request_logging(request: Request, call_next):
    request_id = uuid.uuid4().hex
    request.state.request_id = request_id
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
    response.headers["X-EJ-API-Fingerprint"] = API_FINGERPRINT
    return response


@app.get("/api/health")
def health():
    try:
        owner_initialized = storage.health_owner_initialized()
    except (OSError, RuntimeError, KeyError, TypeError) as exc:
        logger.error("health_check_failed component=account_store error_type=%s", type(exc).__name__)
        raise HTTPException(
            status_code=503,
            detail="服务已启动，但账号数据文件暂时无法读取；没有执行账号或密码修改。",
        )
    return {
        "status": "ok",
        "app": "English Journey",
        "api_version": app.version,
        "api_fingerprint": API_FINGERPRINT,
        "required_routes": [
            "/api/auth/register",
            "/api/auth/login", "/api/auth/me", "/api/auth/logout",
            "/api/auth/change-password", "/api/admin/users",
            "/api/admin/users/{user_id}/gender",
            "/api/admin/users/{user_id}/reset-password",
            "/api/admin/users/{user_id}/revoke-sessions", "/api/learning/scenarios/today", "/api/learning/scenarios/{scenario_id}/tasks/{task_id}/audio", "/api/learning/practice/listening/{item_id}/audio", "/api/learning/review", "/api/learning/review/{word}/grade", "/api/learning/time/sessions", "/api/learning/time/sessions/{session_id}/heartbeat", "/api/learning/time/sessions/{session_id}/finish", "/api/learning/growth", "/api/learning/speech/engine", "/api/learning/speech/synthesize", "/api/learning/plan", "/_local/account-store",
        ],
        "persistence": "json-file-development-store",
        "account_store": "ready",
        "account_store_fingerprint": storage.store_path_fingerprint(),
        "owner_initialized": owner_initialized,
    }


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


@app.get("/_local/account-store")
def local_account_store(request: Request):
    if not request.client or not _is_loopback_host(request.client.host):
        raise HTTPException(status_code=403, detail="仅允许本机读取账号存储位置。")
    return {
        "account_store_path": storage.store_path(),
        "account_store_fingerprint": storage.store_path_fingerprint(),
    }


# Authentication and account-management routes are owned exclusively by auth.router.
# The old route implementations are archived in Git history and are not mounted.
app.include_router(auth_router)


class TaskSubmission(BaseModel):
    answer: str = Field(min_length=1, max_length=200)
    submission_id: str = Field(min_length=16, max_length=80)
    speech_evidence_token: str | None = Field(default=None, min_length=20, max_length=100)


class VocabularyLookupInput(BaseModel):
    word: str = Field(min_length=1, max_length=80)
    context: str = Field(default="", max_length=500)


class ProfilePreferencesInput(BaseModel):
    daily_goal_minutes: int | None = Field(default=None, ge=15, le=180)


class VocabularyReviewGrade(BaseModel):
    rating: str = Field(pattern="^(again|remember)$")

class StudySessionStart(BaseModel):
    activity: str = Field(pattern="^(lesson|practice|diagnostic)$")


class StudySessionHeartbeat(BaseModel):
    active: bool = True


class CharacterSpeechInput(BaseModel):
    text: str = Field(min_length=1, max_length=400)
    character: str = Field(pattern="^(leon|emma|venus|clara)$")
    pace: float = Field(default=1.0, ge=0.80, le=1.15)


class StoryIdentityInput(BaseModel):
    gender: str = Field(pattern="^(male|female)$")
    confirmed: bool


class SkillPracticeSubmission(BaseModel):
    item_id: str = Field(min_length=1, max_length=80)
    answer: str = Field(min_length=1, max_length=500)
    submission_id: str = Field(min_length=16, max_length=80)


@app.get("/api/learning/speech/engine")
def get_local_speech_engine(user=Depends(current_user)):
    diagnostic_result = storage.latest_diagnostic_result(user["id"])
    level = diagnostic_result.get("estimated_level") if diagnostic_result else None
    return local_tts.engine_status(level)


@app.post("/api/learning/speech/synthesize")
def synthesize_character_speech(payload: CharacterSpeechInput, user=Depends(current_user)):
    diagnostic_result = storage.latest_diagnostic_result(user["id"])
    level = diagnostic_result.get("estimated_level") if diagnostic_result else None
    learner_factor = local_tts.speed_factor_for_level(level)
    speed_factor = min(payload.pace, learner_factor)
    try:
        audio = local_tts.synthesize_wav(payload.text, payload.character, speed_factor=speed_factor)
    except (RuntimeError, ValueError) as exc:
        raise HTTPException(status_code=503 if isinstance(exc, RuntimeError) else 422, detail=str(exc))
    return StreamingResponse(
        iter([audio]),
        media_type="audio/wav",
        headers={"Cache-Control": "no-store", "X-EJ-Voice-Engine": "kokoro-local"},
    )


@app.get("/api/learning/scenarios/{scenario_id}/tasks/{task_id}/audio")
def play_listening_task_audio(scenario_id: str, task_id: str, user=Depends(current_user)):
    scenario = learning.find_scenario(scenario_id)
    task = next((item for item in scenario["tasks"] if item["id"] == task_id), None) if scenario else None
    if task is None or task.get("skill") != "listening" or not str(task.get("audio_text") or "").strip():
        raise HTTPException(status_code=404, detail="听力音频不存在或任务无效")
    diagnostic_result = storage.latest_diagnostic_result(user["id"])
    level = diagnostic_result.get("estimated_level") if diagnostic_result else None
    speed_factor = local_tts.speed_factor_for_level(level)
    try:
        audio = local_tts.synthesize_wav(str(task["audio_text"]), "emma", speed_factor=speed_factor)
    except (RuntimeError, ValueError) as exc:
        raise HTTPException(status_code=503 if isinstance(exc, RuntimeError) else 422, detail=str(exc))
    return StreamingResponse(
        iter([audio]),
        media_type="audio/wav",
        headers={"Cache-Control": "private, no-store", "X-EJ-Voice-Engine": "kokoro-local"},
    )


@app.get("/api/learning/practice/listening/{item_id}/audio")
def play_focused_listening_audio(item_id: str, user=Depends(current_user)):
    try:
        item = skill_practice.get_item("listening", item_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc).strip("'"))
    if item.get("kind") != "listen_choice" or not str(item.get("audio_text") or "").strip():
        raise HTTPException(status_code=404, detail="专项听力音频不存在")
    diagnostic_result = storage.latest_diagnostic_result(user["id"])
    level = diagnostic_result.get("estimated_level") if diagnostic_result else None
    speed_factor = local_tts.speed_factor_for_level(level)
    try:
        audio = local_tts.synthesize_wav(str(item["audio_text"]), "emma", speed_factor=speed_factor)
    except (RuntimeError, ValueError) as exc:
        raise HTTPException(status_code=503 if isinstance(exc, RuntimeError) else 422, detail=str(exc))
    return StreamingResponse(
        iter([audio]),
        media_type="audio/wav",
        headers={"Cache-Control": "private, no-store", "X-EJ-Voice-Engine": "kokoro-local"},
    )


@app.post("/api/learning/speech/transcribe")
def transcribe_speech(
    audio: UploadFile = File(...),
    scenario_id: str = Form(...),
    task_id: str = Form(...),
    user=Depends(current_user),
):
    try:
        scenario = learning.find_scenario(scenario_id)
        task = next((item for item in scenario["tasks"] if item["id"] == task_id), None) if scenario else None
        if task is None or task.get("kind") != "spoken_response":
            raise HTTPException(status_code=422, detail="录音凭证只能用于当前有效的情境口语任务")
        result = speech_service.transcribe_upload(audio)
        transcript = str(result.get("transcript") or "").strip()
        if not transcript:
            raise HTTPException(status_code=422, detail="没有识别到可提交的英语表达")
        token = storage.issue_speech_evidence_token(user["id"], transcript, scenario_id, task_id)
        return {**result, "speech_evidence_token": token}
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    finally:
        audio.file.close()


@app.post("/api/learning/words/lookup")
def lookup_vocabulary(payload: VocabularyLookupInput, user=Depends(current_user)):
    try:
        definition = vocabulary.lookup(payload.word, payload.context)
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
    states = {item["word"]: item for item in storage.list_vocabulary_review_states(user["id"])}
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
    now = datetime.now(timezone.utc)
    due_items = []
    next_due_at = None
    for word, item in grouped.items():
        state = states.get(word, {})
        due_at = state.get("due_at")
        if not due_at:
            due_at = now.isoformat()
        item.update({
            "repetitions": int(state.get("repetitions", 0)),
            "interval_days": int(state.get("interval_days", 0)),
            "due_at": due_at,
            "review_status": state.get("status", "new"),
            "is_due": datetime.fromisoformat(due_at) <= now,
        })
        if item["is_due"]:
            due_items.append(item)
        elif next_due_at is None or due_at < next_due_at:
            next_due_at = due_at
    queue = sorted(due_items, key=lambda item: (-item["lookup_count"], item["word"]))
    return {
        "total_words": len(grouped),
        "due_words": len(queue),
        "total_lookups": len(records),
        "next_due_at": next_due_at,
        "items": queue,
    }


@app.post("/api/learning/review/{word}/grade")
def grade_vocabulary_review(word: str, payload: VocabularyReviewGrade, user=Depends(current_user)):
    try:
        state = storage.grade_vocabulary_review(user["id"], word, payload.rating)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    if state is None:
        raise HTTPException(status_code=404, detail="复习词汇不存在")
    return {
        "word": state["word"],
        "repetitions": state["repetitions"],
        "interval_days": state["interval_days"],
        "due_at": state["due_at"],
        "status": state["status"],
        "feedback_zh": "已安排稍后再次练习。" if payload.rating == "again" else "记忆结果已记录，系统会按间隔安排下一次复习。",
    }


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
def today_scenario(response: Response, user=Depends(current_user), exclude_scenario_id: str | None = None, scenario_id: str | None = None):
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
    plan = learning_plan.build_plan(
        storage.latest_diagnostic_result(user["id"]),
        evidence,
    )
    if scenario_id:
        scenario = learning.find_scenario(scenario_id)
        if scenario is None:
            raise HTTPException(status_code=404, detail="学习场景不存在")
    else:
        # Select from unfinished scenes using the learner's current verified priorities
        # and scene history, rather than always returning the first catalogue item.
        selected_id = learning_plan.choose_scenario(available_scenarios, plan, evidence)
        scenario = learning.find_scenario(selected_id) if selected_id else None
    if scenario is None:
        raise HTTPException(status_code=503, detail="暂时没有可用的学习情境，请稍后重试")
    # After a repeated, verified writing issue is practised, bring it back once
    # in a different story scene to check transfer rather than memorisation.
    tasks = list(scenario["tasks"])
    dialogues = list(scenario["dialogues"])
    weak_points = error_insights.build_error_insights(evidence)
    transfer = next(
        (
            item for item in weak_points["recurring_errors"]
            if item.get("domain") == "written"
            and item.get("pattern_tag") in learning.TRANSFER_PATTERNS
            and scenario["id"] not in {
                str(record.get("scenario_id") or "")
                for record in evidence
                if record.get("correct") is False
                and item.get("pattern_tag") in record.get("error_tags", [])
            }
            and not any(
                record.get("scenario_id") == scenario["id"]
                and record.get("task_id") == "transfer-" + str(item["pattern_tag"])
                for record in evidence
            )
        ),
        None,
    )
    if transfer:
        transfer_task = learning.build_transfer_task(scenario["id"], str(transfer["pattern_tag"]))
        if transfer_task:
            tasks.append(transfer_task)
            transfer_dialogue = learning.build_transfer_dialogue(str(transfer["pattern_tag"]))
            if not transfer_dialogue:
                raise HTTPException(status_code=503, detail="迁移练习缺少对应的情境对话，已阻止加载不完整课程")
            dialogues.append(transfer_dialogue)
    scenario_payload = {**scenario, "tasks": tasks, "dialogues": dialogues}
    content_issues = learning.scenario_content_issues(scenario_payload)
    if content_issues:
        logger.error("invalid_scenario_content scenario_id=%s issues=%s", scenario["id"], content_issues)
        raise HTTPException(status_code=503, detail="学习情境内容未通过完整性检查：" + "；".join(content_issues))
    identity = storage.get_user_identity(user["id"])
    protagonist = identity["protagonist"] if identity else "leon"
    response.headers["X-EJ-Scenario-ID"] = scenario["id"]
    response.headers["X-EJ-Requested-Scenario-ID"] = scenario_id or ""
    # This payload is personalised by learner evidence and protagonist identity.
    # Never let a browser or intermediary reuse a stale or cross-account scene.
    response.headers["Cache-Control"] = "private, no-store"
    return learning.public_scenario(scenario_payload, protagonist=protagonist)


@app.post("/api/learning/scenarios/{scenario_id}/tasks/{task_id}/submit")
def submit_learning_task(scenario_id: str, task_id: str, payload: TaskSubmission, user=Depends(current_user)):
    try:
        result = learning.evaluate(scenario_id, task_id, payload.answer)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc).strip("'"))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    task_definition = next((task for task in learning.find_scenario(scenario_id)["tasks"] if task["id"] == task_id), None)
    if task_definition is None and task_id.startswith("transfer-"):
        task_definition = learning.build_transfer_task(scenario_id, task_id.removeprefix("transfer-"))
    if task_definition is None:
        raise HTTPException(status_code=404, detail="任务不存在")
    if task_definition["kind"] == "spoken_response" and not payload.speech_evidence_token:
        raise HTTPException(status_code=422, detail="这是一道口语任务，请通过录音提交；手动输入不会计入口语学习记录。")
    if payload.speech_evidence_token:
        if task_definition["kind"] != "spoken_response":
            raise HTTPException(status_code=422, detail="录音凭证只能用于口语任务")
        try:
            storage.validate_speech_evidence_token(
                user["id"], payload.speech_evidence_token, payload.answer, scenario_id, task_id,
            )
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc))
    is_recorded_speech = task_definition["kind"] == "spoken_response"
    modality = "spoken" if is_recorded_speech else (
        "written" if task_definition["kind"] == "short_text" else "recognition"
    )
    record = None
    if result["correct"] is not None:
        evidence = {
            "user_id": user["id"], "scenario_id": scenario_id, "task_id": task_id,
            "answer": payload.answer, "correct": result["correct"],
            "skill": task_definition["skill"], "modality": modality,
            "submission_id": payload.submission_id,
            "error_tags": result.get("error_tags", []),
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        if is_recorded_speech:
            evidence["speech_evidence_token"] = payload.speech_evidence_token
        try:
            record = storage.append_learning_evidence(evidence)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc))
    identity = storage.get_user_identity(user["id"])
    if identity and identity["protagonist"] == "emma":
        result["feedback_zh"] = learning.swap_character_names(result["feedback_zh"])
    return {**result, **({"evidence_id": record["id"]} if record else {}), **({"duplicate_submission": True} if record and record.get("_duplicate_submission") else {})}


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


@app.post("/api/learning/time/sessions")
def start_learning_time_session(payload: StudySessionStart, user=Depends(current_user)):
    try:
        return storage.start_study_session(user["id"], payload.activity)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))


@app.post("/api/learning/time/sessions/{session_id}/heartbeat")
def heartbeat_learning_time_session(session_id: str, payload: StudySessionHeartbeat, user=Depends(current_user)):
    result = storage.heartbeat_study_session(user["id"], session_id, payload.active)
    if result is None:
        raise HTTPException(status_code=404, detail="学习计时会话不存在或已结束")
    return {"duration_seconds": result["duration_seconds"], "is_active": result["is_active"]}


@app.post("/api/learning/time/sessions/{session_id}/finish")
def finish_learning_time_session(session_id: str, user=Depends(current_user)):
    result = storage.finish_study_session(user["id"], session_id)
    if result is None:
        raise HTTPException(status_code=404, detail="学习计时会话不存在或已结束")
    return {"duration_seconds": result["duration_seconds"], "ended_at": result["ended_at"]}


@app.get("/api/learning/growth")
def learning_growth(timezone_offset_minutes: int = 0, user=Depends(current_user)):
    from datetime import timedelta

    offset = max(-840, min(840, int(timezone_offset_minutes)))
    sessions = storage.list_study_sessions(user["id"])
    evidence = storage.list_learning_evidence(user["id"])
    now_utc = datetime.now(timezone.utc)
    today = (now_utc - timedelta(minutes=offset)).date()
    days = [today - timedelta(days=delta) for delta in range(13, -1, -1)]
    daily = {
        day.isoformat(): {"date": day.isoformat(), "minutes": 0.0, "tasks": 0, "correct": 0}
        for day in days
    }

    def local_date(raw: str):
        value = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return (value.astimezone(timezone.utc) - timedelta(minutes=offset)).date()

    dated_sessions = []
    for session in sessions:
        try:
            day = local_date(session["started_at"])
            dated_sessions.append((day, session))
            if day.isoformat() in daily:
                daily[day.isoformat()]["minutes"] += max(0, int(session.get("duration_seconds", 0))) / 60
        except (KeyError, TypeError, ValueError):
            continue

    skill_weeks: dict[str, dict[str, dict[str, float]]] = {}
    for item in evidence:
        try:
            day = local_date(item["created_at"])
            if day.isoformat() in daily and item.get("correct") in (True, False):
                daily[day.isoformat()]["tasks"] += 1
                daily[day.isoformat()]["correct"] += int(item["correct"])
            skill = item.get("skill")
            if skill not in learning_plan.SKILL_NAMES:
                continue
            if skill == "pronunciation":
                assessment = item.get("pronunciation")
                if not skill_practice.has_reliable_pronunciation_score(assessment):
                    continue
                measured_score = float(assessment["score"])
            else:
                if item.get("correct") not in (True, False):
                    continue
                if skill in {"speaking", "writing"}:
                    expected = "spoken" if skill == "speaking" else "written"
                    if skill_practice.evidence_modality(item) != expected:
                        continue
                measured_score = 100.0 if item["correct"] else 0.0
            age = (today - day).days
            if not 0 <= age < 28:
                continue
            week = (day - timedelta(days=day.weekday())).isoformat()
            bucket = skill_weeks.setdefault(skill, {}).setdefault(week, {"score_sum": 0.0, "total": 0})
            bucket["total"] += 1
            bucket["score_sum"] += measured_score
        except (KeyError, TypeError, ValueError):
            continue

    daily_series = [
        {**item, "minutes": round(item["minutes"], 1)}
        for item in daily.values()
    ]
    recent_7 = daily_series[-7:]
    previous_7 = daily_series[-14:-7]
    last_7_minutes = round(sum(item["minutes"] for item in recent_7), 1)
    previous_7_minutes = round(sum(item["minutes"] for item in previous_7), 1)
    time_change_minutes = round(last_7_minutes - previous_7_minutes, 1)
    if previous_7_minutes > 0:
        time_change_percent = round(time_change_minutes / previous_7_minutes * 100)
        time_trend = "比前一周增加" if time_change_minutes > 0 else "比前一周减少" if time_change_minutes < 0 else "与前一周持平"
        time_trend += f" {abs(time_change_minutes):.1f} 分钟（{abs(time_change_percent)}%）"
    elif last_7_minutes > 0:
        time_change_percent = None
        time_trend = "本周已有有效学习记录；前一周没有时长数据，暂不计算增幅"
    else:
        time_change_percent = None
        time_trend = "暂时没有足够的学习时长记录"
    active_days_previous_7 = sum(1 for item in previous_7 if item["minutes"] >= 1)
    last_30_minutes = round(sum(
        max(0, int(session.get("duration_seconds", 0))) / 60
        for day, session in dated_sessions if 0 <= (today - day).days < 30
    ), 1)
    goal = storage.get_user_preferences(user["id"])["daily_goal_minutes"]
    today_minutes = round(daily_series[-1]["minutes"], 1)
    skill_trends = []
    for skill, weeks in skill_weeks.items():
        points = [
            {"week": week, "accuracy": round(values["score_sum"] / values["total"]), "attempts": values["total"]}
            for week, values in sorted(weeks.items()) if values["total"] >= 3
        ]
        if points:
            consecutive_weeks = False
            if len(points) >= 2:
                previous_week = datetime.fromisoformat(points[-2]["week"]).date()
                latest_week = datetime.fromisoformat(points[-1]["week"]).date()
                consecutive_weeks = (latest_week - previous_week).days == 7
            change = points[-1]["accuracy"] - points[-2]["accuracy"] if consecutive_weeks else None
            skill_trends.append({
                "skill": skill,
                "skill_zh": learning_plan.SKILL_NAMES[skill],
                "change_percentage_points": change,
                "trend_zh": (
                    "提升中" if change is not None and change >= 5
                    else "需要巩固" if change is not None and change <= -5
                    else "保持观察" if change is not None
                    else "证据不足，继续观察"
                ),
                "points": points,
            })
    return {
        "timezone_offset_minutes": offset,
        "daily_goal_minutes": goal,
        "today_minutes": today_minutes,
        "last_7_days_minutes": last_7_minutes,
        "previous_7_days_minutes": previous_7_minutes,
        "weekly_time_change_minutes": time_change_minutes,
        "weekly_time_change_percent": time_change_percent,
        "study_time_trend_zh": time_trend,
        "active_days_previous_7": active_days_previous_7,
        "last_30_days_minutes": last_30_minutes,
        "goal_progress_percent": min(100, round(today_minutes / max(goal, 1) * 100)),
        "active_days_7": sum(1 for item in recent_7 if item["minutes"] >= 1),
        "session_count_7": sum(1 for day, session in dated_sessions if 0 <= (today - day).days < 7 and int(session.get("duration_seconds", 0)) > 0),
        "daily": daily_series,
        "skill_trends": skill_trends,
        "note_zh": "学习时长只统计前台学习或专项练习会话；切到后台、离开页面或长时间无心跳会暂停。能力趋势只使用可验证的练习证据，证据不足时不画趋势。",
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


@app.get("/api/learning/weak-points")
def get_learning_weak_points(user=Depends(current_user)):
    return error_insights.build_error_insights(storage.list_learning_evidence(user["id"]))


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
    # Spoken skills must arrive through the recording endpoint. Accepting a typed
    # transcript here would let keyboard input masquerade as speaking evidence.
    if skill in {"speaking", "pronunciation"}:
        raise HTTPException(status_code=422, detail="口语和发音练习必须通过录音提交；手动输入不会计入口语或发音评估。")
    try:
        result = skill_practice.evaluate(skill, payload.item_id, payload.answer)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc).strip("'"))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    record = None
    if result["correct"] is not None:
        try:
            record = storage.append_learning_evidence({
                "user_id": user["id"],
                "scenario_id": f"focused-{skill}",
                "task_id": payload.item_id,
                "answer": payload.answer,
                "correct": result["correct"],
                "skill": skill,
                "modality": skill_practice.evidence_modality({
                    "scenario_id": f"focused-{skill}",
                    "task_id": payload.item_id,
                    "skill": skill,
                }),
                "source": "focused_practice",
                "submission_id": payload.submission_id,
                "error_tags": result.get("error_tags", []),
                "created_at": datetime.now(timezone.utc).isoformat(),
            })
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc))
    diagnostic_result = storage.latest_diagnostic_result(user["id"])
    updated_evidence = storage.list_learning_evidence(user["id"])
    if record is not None:
        result["evidence_id"] = record["id"]
        if record.get("_duplicate_submission"):
            result["duplicate_submission"] = True
    result["mastery"] = skill_practice.skill_snapshot(skill, diagnostic_result, updated_evidence)
    result["next_step_zh"] = "回到一个新的故事情境，看看能否自然使用刚练习的内容。"
    return result

@app.post("/api/learning/practice/{skill}/submit-recording")
def submit_focused_practice_recording(
    skill: str,
    item_id: str = Form(..., min_length=1, max_length=80),
    audio: UploadFile = File(...),
    submission_id: str = Form(..., min_length=16, max_length=80),
    user=Depends(current_user),
):
    try:
        if skill not in {"speaking", "pronunciation"}:
            raise HTTPException(status_code=404, detail="录音练习只支持口语和发音专项。")
        item = skill_practice.get_item(skill, item_id)
        if item["kind"] not in {"speak_response", "repeat"}:
            raise HTTPException(status_code=422, detail="这道练习暂不支持录音提交。")
        expected_texts = skill_practice.expected_speech_texts(skill, item_id)
        if not expected_texts:
            raise HTTPException(status_code=422, detail="这道练习暂时没有可供发音对照的示范句。")
        analysis = speech_service.transcribe_upload(
            audio,
            expected_texts,
            use_transcript_as_reference=(skill == "speaking"),
        )
        transcript = str(analysis.get("transcript") or "").strip()
        result = skill_practice.evaluate(skill, item_id, transcript)
        pronunciation = analysis.get("pronunciation")
        record = None
        if result["correct"] is not None:
            record = storage.append_learning_evidence({
                "user_id": user["id"],
                "scenario_id": f"focused-{skill}",
                "task_id": item_id,
                "answer": transcript,
                "correct": result["correct"],
                "skill": skill,
                "modality": "spoken",
                "source": "focused_practice_recording",
                "submission_id": submission_id,
                "pronunciation": pronunciation,
                "created_at": datetime.now(timezone.utc).isoformat(),
            })
        diagnostic_result = storage.latest_diagnostic_result(user["id"])
        updated_evidence = storage.list_learning_evidence(user["id"])
        if record is not None:
            result["evidence_id"] = record["id"]
            if record.get("_duplicate_submission"):
                result["duplicate_submission"] = True
        result["mastery"] = skill_practice.skill_snapshot(skill, diagnostic_result, updated_evidence)
        result["next_step_zh"] = "回到一个新的故事情境，看看能否自然使用刚练习的内容。"
        result["transcript"] = transcript
        result["pronunciation"] = pronunciation
        return result
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc).strip("'"))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    finally:
        audio.file.close()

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
def get_learning_plan(timezone_offset_minutes: int = 0, user=Depends(current_user)):
    from datetime import timedelta
    offset = max(-840, min(840, int(timezone_offset_minutes)))
    now = datetime.now(timezone.utc)
    local_today = (now - timedelta(minutes=offset)).date()
    preferences = storage.get_user_preferences(user["id"])
    due_count = 0
    for item in storage.list_vocabulary_review_states(user["id"]):
        try:
            due_at = datetime.fromisoformat(str(item.get("due_at", "")).replace("Z", "+00:00"))
            if due_at.tzinfo is None:
                due_at = due_at.replace(tzinfo=timezone.utc)
            due_count += int(due_at <= now)
        except (TypeError, ValueError):
            due_count += 1
    today_minutes = 0.0
    for session in storage.list_study_sessions(user["id"]):
        try:
            started = datetime.fromisoformat(session["started_at"])
            if started.tzinfo is None:
                started = started.replace(tzinfo=timezone.utc)
            if (started.astimezone(timezone.utc) - timedelta(minutes=offset)).date() == local_today:
                today_minutes += max(0.0, float(session.get("duration_seconds", 0.0))) / 60
        except (KeyError, TypeError, ValueError):
            continue
    return learning_plan.build_plan(
        storage.latest_diagnostic_result(user["id"]),
        storage.list_learning_evidence(user["id"]),
        goal_minutes=preferences["daily_goal_minutes"],
        review_due_count=due_count,
        study_minutes_today=today_minutes,
    )
