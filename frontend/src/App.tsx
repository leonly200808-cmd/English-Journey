import Diagnostic from "./Diagnostic";
import { useEffect, useState, type CSSProperties, type FormEvent } from "react";

type Tab = "home" | "learn" | "growth" | "practice" | "me" | "diagnostic";
type Gender = "male" | "female" | "unspecified";
type User = { id: number; username: string; role: string; is_active: boolean; gender?: Gender };
type StoryProtagonist = "leon" | "emma";
type Option = { id: string; text: string };
type DialogueLine = { speaker: "emma" | "leon"; text: string; translation_zh: string };
type Task = { id: string; kind: string; skill: string; prompt: string; instruction_zh: string; options?: Option[] };
type Scenario = { id: string; title: string; summary: string; estimated_minutes: number; skills: string[]; dialogues: DialogueLine[][]; tasks: Task[] };
type Submission = { correct: boolean; correct_option_id: string; feedback_zh: string };
type Overview = { completed_tasks: number; correct_tasks: number; total_attempts: number; evidence: Array<{ task_id: string; scenario_id: string; correct: boolean }> };
type StudyPlan = { daily_goal_minutes: number; estimated_level: string; priority_skills: Array<{skill:string;label_zh:string;estimated_accuracy:number;evidence_count:number;basis:string}>; daily_blocks: Array<{minutes:number;focus:string;skills:string[]}>; adaptive:boolean; note_zh:string };
const skillLabels: Record<string, string> = { speaking: "口语", listening: "听力", vocabulary: "词汇", grammar: "语法", reading: "阅读", writing: "写作", pronunciation: "发音" };
type WordCard = { word: string; phonetic: string; meaning: string; lookup_count: number; added_to_review?: boolean; is_mastered?: boolean };
type ReviewWord = { word: string; phonetic: string; meaning: string; lookup_count: number; contexts: string[] };
type SkillProgress = { skill: string; label_zh: string; estimated_level: string; accuracy: number | null; evidence_count: number; practice_attempts: number; status_zh: string; measurement_note_zh?: string };
type FocusedPractice = { skill: string; skill_zh: string; level: string; item: { id: string; kind: string; prompt: string; options?: string[]; audio_text?: string }; mastery: SkillProgress };
type FocusedResult = { correct: boolean; feedback_zh: string; correct_answer: string; mastery: SkillProgress; next_step_zh: string };

export default function App() {
  const [token, setToken] = useState(() => localStorage.getItem("ej_token") || "");
  const [user, setUser] = useState<User | null>(null);
  const [loginName, setLoginName] = useState("Leon");
  const [loginPassword, setLoginPassword] = useState("");
  const [authMode, setAuthMode] = useState<"login" | "register">("login");
  const [registerName, setRegisterName] = useState("");
  const [registerPassword, setRegisterPassword] = useState("");
  const [registerConfirmation, setRegisterConfirmation] = useState("");
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmNewPassword, setConfirmNewPassword] = useState("");
  const [passwordError, setPasswordError] = useState("");
  const [passwordLoading, setPasswordLoading] = useState(false);
  const [showChangePasswordModal, setShowChangePasswordModal] = useState(false);
  const [showLogoutConfirm, setShowLogoutConfirm] = useState(false);
  const [adminUsers, setAdminUsers] = useState<User[]>([]);
  const [adminUsersLoading, setAdminUsersLoading] = useState(false);
  const [adminUsersError, setAdminUsersError] = useState("");
  const [adminUserSearch, setAdminUserSearch] = useState("");
  const [showAdminUsersModal, setShowAdminUsersModal] = useState(false);
  const [selectedAdminUserId, setSelectedAdminUserId] = useState<number | null>(null);
  const [resetPasswordUserId, setResetPasswordUserId] = useState<number | null>(null);
  const [resetPasswordValue, setResetPasswordValue] = useState("");
  const [resetPasswordConfirm, setResetPasswordConfirm] = useState("");
  const [resetPasswordLoading, setResetPasswordLoading] = useState(false);
  const [newAccountName, setNewAccountName] = useState("");
  const [newAccountPassword, setNewAccountPassword] = useState("");
  const [newAccountRole, setNewAccountRole] = useState<"learner" | "admin">("learner");
  const [newAccountLoading, setNewAccountLoading] = useState(false);
  const [newAccountNotice, setNewAccountNotice] = useState("");
  const [authNotice, setAuthNotice] = useState("");
  const [authError, setAuthError] = useState("");
  const [authLoading, setAuthLoading] = useState(false);
  const [checkingSession, setCheckingSession] = useState(Boolean(token));
  const [sessionError, setSessionError] = useState("");
  const [sessionRetry, setSessionRetry] = useState(0);
  const [tab, setTab] = useState<Tab>("home");
  const [scenario, setScenario] = useState<Scenario | null>(null);
  const [overview, setOverview] = useState<Overview | null>(null);
  const [taskIndex, setTaskIndex] = useState(0);
  const [selected, setSelected] = useState("");
  const [submission, setSubmission] = useState<Submission | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [lessonError, setLessonError] = useState("");
  const [lookup, setLookup] = useState<WordCard | null>(null);
  const [reviewWords, setReviewWords] = useState<ReviewWord[]>([]);
  const [showHint, setShowHint] = useState(false);
  const [showChineseHelp, setShowChineseHelp] = useState(false);
  const [goalMinutes, setGoalMinutes] = useState(60);
  const [storyProtagonist, setStoryProtagonist] = useState<StoryProtagonist | null>(null);
  const [profilePreferencesLoaded, setProfilePreferencesLoaded] = useState(false);
  const [identityPromptDismissed, setIdentityPromptDismissed] = useState(() => typeof window !== "undefined" && window.localStorage.getItem("english-journey-identity-prompt-dismissed") === "1");
  const [protagonistChoice, setProtagonistChoice] = useState<StoryProtagonist | null>(null);
  const [protagonistConfirm, setProtagonistConfirm] = useState(false);
  const [protagonistSaving, setProtagonistSaving] = useState(false);
  const [protagonistError, setProtagonistError] = useState("");
  const [genderSaving, setGenderSaving] = useState(false);
  const [genderError, setGenderError] = useState("");
  const [hasDiagnostic, setHasDiagnostic] = useState(false);
  const [studyPlan, setStudyPlan] = useState<StudyPlan | null>(null);
  const [skillProgress, setSkillProgress] = useState<SkillProgress[]>([]);
  const [focusedSkill, setFocusedSkill] = useState("");
  const [focusedPractice, setFocusedPractice] = useState<FocusedPractice | null>(null);
  const [focusedAnswer, setFocusedAnswer] = useState("");
  const [focusedResult, setFocusedResult] = useState<FocusedResult | null>(null);
  const [focusedLoading, setFocusedLoading] = useState(false);
  const [focusedError, setFocusedError] = useState("");

  function clearLearnerState() {
    setStoryProtagonist(null);
    setProfilePreferencesLoaded(false);
    setProtagonistChoice(null);
    setProtagonistConfirm(false);
    setProtagonistError("");
    setScenario(null);
    setOverview(null);
    setTaskIndex(0);
    setSelected("");
    setSubmission(null);
    setSubmitting(false);
    setLessonError("");
    setLookup(null);
    setReviewWords([]);
    setGoalMinutes(60);
    setShowHint(false);
    setShowChineseHelp(false);
    setHasDiagnostic(false);
    setStudyPlan(null);
    setSkillProgress([]);
    setFocusedSkill("");
    setFocusedPractice(null);
    setFocusedAnswer("");
    setFocusedResult(null);
    setFocusedLoading(false);
    setFocusedError("");
    setTab("home");
  }

  useEffect(() => {
    if (!token) { setUser(null); setSessionError(""); setCheckingSession(false); return; }
    let active = true;
    setCheckingSession(true);
    setSessionError("");
    fetch("/api/auth/me", { headers: { Authorization: "Bearer " + token } })
      .then(async response => {
        const body = await response.json().catch(() => ({}));
        if (response.status === 401) throw new Error("SESSION_INVALID");
        if (!response.ok) throw new Error("SESSION_SERVICE_UNAVAILABLE");
        return body as User;
      })
      .then(account => { if (active) { setUser(account); setSessionError(""); } })
      .catch(error => {
        if (!active) return;
        setUser(null);
        if (error instanceof Error && error.message === "SESSION_INVALID") {
          localStorage.removeItem("ej_token");
          setToken("");
          clearLearnerState();
          setSessionError("");
        } else {
          setSessionError("暂时无法验证登录状态。你的登录信息已保留，请确认 Mac 上的 English Journey 服务已启动后重试。");
        }
      })
      .finally(() => { if (active) setCheckingSession(false); });
    return () => { active = false; };
  }, [token, sessionRetry]);

  useEffect(() => {
    if (!token || !user || user.role !== "super_admin" || tab !== "me") return;
    let active = true;
    setAdminUsersLoading(true);
    setAdminUsersError("");
    fetch("/api/admin/users", { headers: { Authorization: "Bearer " + token } })
      .then(async response => {
        const body = await response.json().catch(() => ({}));
        if (!response.ok) throw new Error(body.detail || "无法读取用户列表");
        return body as User[];
      })
      .then(rows => { if (active) setAdminUsers(rows); })
      .catch(error => { if (active) setAdminUsersError(error instanceof Error ? error.message : "用户列表加载失败"); })
      .finally(() => { if (active) setAdminUsersLoading(false); });
    return () => { active = false; };
  }, [token, user, tab]);

  useEffect(() => {
    if (!token || !user) return;
    let active = true;
    const headers = { Authorization: "Bearer " + token };
    Promise.all([
      fetch("/api/learning/scenarios/today", { headers }).then(async response => {
        const body = await response.json().catch(() => ({}));
        if (!response.ok) throw new Error(body.detail || "暂时无法加载今日情境");
        return body as Scenario;
      }),
      fetch("/api/learning/overview", { headers }).then(async response => {
        const body = await response.json().catch(() => ({}));
        if (!response.ok) throw new Error(body.detail || "暂时无法加载学习记录");
        return body as Overview;
      })
    ]).then(([today, progress]) => {
      if (active) { setScenario(today); setOverview(progress); setLessonError(""); }
    }).catch(error => { if (active) setLessonError(error instanceof Error ? error.message : "学习内容加载失败"); });
    return () => { active = false; };
  }, [token, user]);

  useEffect(() => {
    if (!token || !user) return;
    fetch("/api/learning/diagnostic/result", { headers: { Authorization: "Bearer " + token } })
      .then(response => response.json())
      .then(result => setHasDiagnostic(Boolean(result)))
      .catch(() => setHasDiagnostic(false));
  }, [token, user]);

  useEffect(() => {
    if (!token || !user) return;
    setProfilePreferencesLoaded(false);
    fetch("/api/profile/preferences", { headers: { Authorization: "Bearer " + token } })
      .then(response => response.ok ? response.json() : null)      .then(value => {
        if (value?.daily_goal_minutes) setGoalMinutes(value.daily_goal_minutes);
        if (value?.story_protagonist === "leon" || value?.story_protagonist === "emma") setStoryProtagonist(value.story_protagonist);
        else setStoryProtagonist(null);
      })
      .catch(() => setStoryProtagonist(null))
      .finally(() => setProfilePreferencesLoaded(true));
  }, [token, user]);

  useEffect(() => {
    if (!token || !user) return;
    fetch("/api/learning/review", { headers: { Authorization: "Bearer " + token } })
      .then(response => response.ok ? response.json() : null)
      .then(value => setReviewWords(value?.items ?? []))
      .catch(() => setReviewWords([]));
  }, [token, user]);

  useEffect(() => {
    if (!token || !user || (tab !== "growth" && tab !== "practice")) return;
    fetch("/api/learning/skills", { headers: { Authorization: "Bearer " + token } })
      .then(async response => {
        const body = await response.json();
        if (!response.ok) throw new Error(body.detail || "能力进度暂时无法加载");
        return body.skills as SkillProgress[];
      })
      .then(setSkillProgress)
      .catch(() => setSkillProgress([]));
  }, [token, user, tab]);

  useEffect(() => {
    if (!token || !user || !hasDiagnostic) return;
    fetch("/api/learning/plan", { headers: { Authorization: "Bearer " + token } })
      .then(async response => {
        const body = await response.json();
        if (!response.ok) throw new Error(body.detail || "学习计划暂时无法加载");
        return body as StudyPlan;
      })
      .then(setStudyPlan)
      .catch(() => setStudyPlan(null));
  }, [token, user, hasDiagnostic]);

  async function loadFocusedPractice(skill: string) {
    setFocusedSkill(skill);
    setFocusedPractice(null);
    setFocusedResult(null);
    setFocusedAnswer("");
    setFocusedError("");
    setFocusedLoading(true);
    try {
      const response = await fetch(`/api/learning/practice/${skill}`, { headers: { Authorization: "Bearer " + token } });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "专项练习暂时无法加载");
      setFocusedPractice(body as FocusedPractice);
    } catch (error) {
      setFocusedError(error instanceof Error ? error.message : "专项练习加载失败");
    } finally {
      setFocusedLoading(false);
    }
  }

  async function returnToStoryAfterPractice() {
    if (!scenario) { startLesson(); return; }
    setFocusedLoading(true);
    try {
      const response = await fetch(`/api/learning/scenarios/today?exclude_scenario_id=${encodeURIComponent(scenario.id)}`, {
        headers: { Authorization: "Bearer " + token }
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "新的故事情境暂时无法加载");
      setScenario(body as Scenario);
      const progressResponse = await fetch("/api/learning/overview", { headers: { Authorization: "Bearer " + token } });
      if (progressResponse.ok) setOverview(await progressResponse.json() as Overview);
      setTaskIndex(0);
      setSelected("");
      setSubmission(null);
      setFocusedPractice(null);
      setFocusedResult(null);
      setFocusedAnswer("");
      setFocusedSkill("");
      setTab("learn");
    } catch (error) {
      setFocusedError(error instanceof Error ? error.message : "暂时无法进入新的故事情境");
    } finally {
      setFocusedLoading(false);
    }
  }

  async function submitFocusedPractice() {
    if (!focusedPractice || !focusedAnswer || focusedLoading || focusedResult) return;
    setFocusedLoading(true);
    setFocusedError("");
    try {
      const response = await fetch(`/api/learning/practice/${focusedPractice.skill}/submit`, {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: "Bearer " + token },
        body: JSON.stringify({ item_id: focusedPractice.item.id, answer: focusedAnswer })
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "提交失败，请重试");
      setFocusedResult(body as FocusedResult);
      const [skillsResponse, planResponse] = await Promise.all([
        fetch("/api/learning/skills", { headers: { Authorization: "Bearer " + token } }),
        fetch("/api/learning/plan", { headers: { Authorization: "Bearer " + token } })
      ]);
      if (skillsResponse.ok) setSkillProgress((await skillsResponse.json()).skills ?? []);
      if (planResponse.ok) setStudyPlan(await planResponse.json() as StudyPlan);
    } catch (error) {
      setFocusedError(error instanceof Error ? error.message : "提交失败，请稍后再试");
    } finally {
      setFocusedLoading(false);
    }
  }

  async function saveGender(gender: Exclude<Gender, "unspecified">) {
    if (!user || user.gender !== "unspecified") return;
    setGenderSaving(true);
    setGenderError("");
    try {
      const response = await fetch("/api/profile/gender", {
        method: "PATCH",
        headers: { "Content-Type": "application/json", Authorization: "Bearer " + token },
        body: JSON.stringify({ gender })
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "性别保存失败，请重试。");
      setUser(body as User);
    } catch (error) {
      setGenderError(error instanceof Error ? error.message : "性别保存失败，请重试。");
    } finally {
      setGenderSaving(false);
    }
  }

  async function saveStoryProtagonist() {
    if (!protagonistChoice || protagonistSaving) return;
    setProtagonistSaving(true);
    setProtagonistError("");
    try {
      const response = await fetch("/api/profile/preferences", {
        method: "PUT",
        headers: { "Content-Type": "application/json", Authorization: "Bearer " + token },
        body: JSON.stringify({ story_protagonist: protagonistChoice })
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "主角选择保存失败，请重试。");
      setStoryProtagonist(protagonistChoice);
      setProtagonistConfirm(false);
      setProtagonistChoice(null);
    } catch (error) {
      setProtagonistError(error instanceof Error ? error.message : "主角选择保存失败，请重试。");
    } finally {
      setProtagonistSaving(false);
    }
  }

  async function saveDailyGoal(value: number) {
    const previous = goalMinutes;
    setGoalMinutes(value);
    try {
      const response = await fetch("/api/profile/preferences", {
        method: "PUT",
        headers: { "Content-Type": "application/json", Authorization: "Bearer " + token },
        body: JSON.stringify({ daily_goal_minutes: value })
      });
      if (!response.ok) throw new Error("每日目标保存失败");
      const planResponse = await fetch("/api/learning/plan", { headers: { Authorization: "Bearer " + token } });
      if (planResponse.ok) setStudyPlan(await planResponse.json() as StudyPlan);
    } catch {
      setGoalMinutes(previous);
    }
  }

  async function handleChangePassword(event: FormEvent) {
    event.preventDefault();
    setPasswordError("");
    if (newPassword !== confirmNewPassword) {
      setPasswordError("两次输入的新密码不一致。");
      return;
    }
    if (newPassword.length < 10) {
      setPasswordError("新密码至少需要 10 位。");
      return;
    }
    setPasswordLoading(true);
    try {
      const response = await fetch("/api/auth/change-password", {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: "Bearer " + token },
        body: JSON.stringify({ current_password: currentPassword, new_password: newPassword })
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "密码修改失败，请稍后重试。");
      const username = user?.username || "Leon";
      localStorage.removeItem("ej_token");
      setLoginName(username);
      setLoginPassword("");
      setToken("");
      setUser(null);
      clearLearnerState();
      setCurrentPassword("");      setNewPassword("");
      setConfirmNewPassword("");
      setShowChangePasswordModal(false);
      setAuthNotice("密码修改成功，请使用新密码重新登录。");
    } catch (error) {
      setPasswordError(error instanceof Error ? error.message : "密码修改失败，请稍后重试。");
    } finally {
      setPasswordLoading(false);
    }
  }

  async function handleCreateManagedUser(event: FormEvent) {
    event.preventDefault();
    setNewAccountNotice("");
    setAdminUsersError("");
    const username = newAccountName.trim();
    if (!/^[A-Za-z0-9_-]{3,32}$/.test(username)) {
      setAdminUsersError("用户名需为 3–32 位英文字母、数字、下划线或连字符。");
      return;
    }
    if (newAccountPassword.length < 10) {
      setAdminUsersError("初始密码至少需要 10 位。");
      return;
    }
    setNewAccountLoading(true);
    try {
      const response = await fetch("/api/admin/users", {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: "Bearer " + token },
        body: JSON.stringify({ username, password: newAccountPassword, role: newAccountRole })
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "创建账号失败");
      setAdminUsers(rows => [...rows.filter(row => row.id !== body.id), body as User].sort((x,y) => x.id-y.id));
      setNewAccountName("");
      setNewAccountPassword("");
      setNewAccountRole("learner");
      setNewAccountNotice("账号创建成功。请将用户名和初始密码安全地交给使用者。");
    } catch (error) {
      setAdminUsersError(error instanceof Error ? error.message : "创建账号失败，请重试。");
    } finally {
      setNewAccountLoading(false);
    }
  }

  async function resetManagedUserPassword(userId: number) {
    setAdminUsersError("");
    if (resetPasswordValue.length < 10) { setAdminUsersError("新密码至少需要 10 位。"); return; }
    if (resetPasswordValue !== resetPasswordConfirm) { setAdminUsersError("两次输入的新密码不一致。"); return; }
    const account = adminUsers.find(row => row.id === userId);
    if (!account || account.role === "super_admin" || account.username.toLocaleLowerCase() === "leon") return;
    setResetPasswordLoading(true);
    try {
      const response = await fetch("/api/admin/users/" + userId + "/reset-password", {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: "Bearer " + token },
        body: JSON.stringify({ new_password: resetPasswordValue })
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "密码重置失败");
      setResetPasswordUserId(null);
      setResetPasswordValue("");
      setResetPasswordConfirm("");
      setNewAccountNotice("已重置 " + account.username + " 的密码。该用户现有登录会话已失效，请将新密码安全地交给对方。");
    } catch (error) {
      setAdminUsersError(error instanceof Error ? error.message : "密码重置失败，请重试。");
    } finally {
      setResetPasswordLoading(false);
    }
  }


  async function updateManagedUser(userId: number, changes: { role?: "learner" | "admin"; active?: boolean }) {
    setAdminUsersError("");
    try {
      const isRoleChange = Boolean(changes.role);
      const url = isRoleChange
        ? "/api/admin/users/" + userId + "/role?role=" + changes.role
        : "/api/admin/users/" + userId + "/status?active=" + String(changes.active);
      const response = await fetch(url, {
        method: "PATCH",
        headers: { Authorization: "Bearer " + token }
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "账号更新失败");
      setAdminUsers(rows => rows.map(row => row.id === userId ? body as User : row));
    } catch (error) {
      setAdminUsersError(error instanceof Error ? error.message : "账号更新失败，请重试。");
    }
  }

  async function updateManagedUserGender(userId: number, gender: Gender) {
    setAdminUsersError("");
    try {
      const response = await fetch("/api/admin/users/" + userId + "/gender", {
        method: "PATCH",
        headers: { "Content-Type": "application/json", Authorization: "Bearer " + token },
        body: JSON.stringify({ gender })
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "性别修改失败");
      setAdminUsers(rows => rows.map(row => row.id === userId ? body as User : row));
    } catch (error) {
      setAdminUsersError(error instanceof Error ? error.message : "性别修改失败，请重试。");
    }
  }

  async function deleteManagedUser(account: User) {
    if (account.role === "super_admin" || account.username.toLocaleLowerCase() === "leon") return;
    const confirmed = window.confirm(`确定删除用户“${account.username}”吗？该账号的登录会话、学习记录、诊断结果和待复习词汇也会一并删除，且无法恢复。`);
    if (!confirmed) return;
    setAdminUsersError("");
    try {
      const response = await fetch("/api/admin/users/" + account.id, {
        method: "DELETE",
        headers: { Authorization: "Bearer " + token }
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "删除用户失败");
      setAdminUsers(rows => rows.filter(row => row.id !== account.id));
    } catch (error) {
      setAdminUsersError(error instanceof Error ? error.message : "删除用户失败，请重试。");
    }
  }


  async function handleRegister(event: FormEvent) {
    event.preventDefault();
    setAuthError("");
    setAuthNotice("");
    if (registerPassword !== registerConfirmation) { setAuthError("两次输入的密码不一致。"); return; }
    if (registerPassword.length < 10) { setAuthError("密码至少需要 10 位。"); return; }
    setAuthLoading(true);
    try {
      const response = await fetch("/api/auth/register", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username: registerName.trim(), password: registerPassword })
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "注册失败，请稍后重试。");
      const loginResponse = await fetch("/api/auth/login", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username: registerName.trim(), password: registerPassword })
      });
      const loginBody = await loginResponse.json().catch(() => ({}));
      if (!loginResponse.ok) throw new Error(loginBody.detail || "账号已创建，请登录后完成性别选择。");
      localStorage.setItem("ej_token", loginBody.access_token);
      setToken(loginBody.access_token);
      setUser(loginBody.user as User);
      setLoginName(registerName.trim());
      setLoginPassword("");
      setRegisterName(""); setRegisterPassword(""); setRegisterConfirmation("");
      setAuthMode("login");
      setAuthNotice("");
    } catch (error) {
      setAuthError(error instanceof Error ? error.message : "注册失败，请稍后重试。");
    } finally { setAuthLoading(false); }
  }

  async function handleLogin(event: FormEvent) {
    event.preventDefault(); setAuthLoading(true); setAuthError("");
    try {
      const response = await fetch("/api/auth/login", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username: loginName.trim(), password: loginPassword })
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "用户名或密码不正确");
      localStorage.setItem("ej_token", body.access_token);
      setToken(body.access_token); setUser(body.user); setLoginPassword("");
    } catch (error) {
      setAuthError(error instanceof Error ? error.message : "登录失败，请稍后重试");
    } finally { setAuthLoading(false); }
  }

  async function handleLogout() {
    try { await fetch("/api/auth/logout", { method: "POST", headers: { Authorization: "Bearer " + token } }); } catch { /* clear local session even when offline */ }
    localStorage.removeItem("ej_token");
    setToken("");
    setUser(null);
    clearLearnerState();
    setAuthMode("login");
    setAuthError("");
    setAuthNotice("");
  }

  const task = scenario?.tasks[taskIndex];
  const tasks = scenario?.tasks ?? [];
  const currentDialogue = scenario?.dialogues?.[taskIndex] ?? [];
  const completedCount = scenario ? new Set((overview?.evidence ?? []).filter(item => item.scenario_id === scenario.id).map(item => item.task_id)).size : 0;
  const progress = tasks.length ? Math.min(100, Math.round((completedCount / tasks.length) * 100)) : 0;
  const isCorrect = submission?.correct === true;

  async function openWord(word: string, context: string) {
    const normalized = word.toLowerCase();
    setLookup({ word: normalized, phonetic: "", meaning: "正在查询词义…", lookup_count: 0 });
    if ("speechSynthesis" in window) {
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(normalized);
      utterance.lang = "en-US";      utterance.rate = 0.78;
      window.speechSynthesis.speak(utterance);
    }
    try {
      const response = await fetch("/api/learning/words/lookup", {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: "Bearer " + token },
        body: JSON.stringify({ word: normalized, context })
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "暂时无法查询这个单词");
      setLookup(body as WordCard);
      const reviewResponse = await fetch("/api/learning/review", { headers: { Authorization: "Bearer " + token } });
      if (reviewResponse.ok) {
        const review = await reviewResponse.json();
        setReviewWords(review.items ?? []);
      }
    } catch (error) {
      setLookup({ word: normalized, phonetic: "", meaning: error instanceof Error ? error.message : "查询失败", lookup_count: 0 });
    }
  }

  function renderWordText(text: string, context: string) {
    return text.split(/(\b[A-Za-z]+(?:'[A-Za-z]+)?\b)/g).map((part, index) =>
      /^[A-Za-z]/.test(part)
        ? <button type="button" className="word-inline" key={index} onClick={() => openWord(part, context)}>{part}</button>
        : part
    );
  }

  // Temporary device-voice fallback only. Dedicated Emma/Leon voice assets will replace this path.
  function speakEnglish(text: string, _speaker?: "emma" | "leon") {
    if (!("speechSynthesis" in window)) {
      setLessonError("当前浏览器暂不支持英语朗读，请换用 Safari 或 Chrome 的最新版本。");
      return;
    }
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = "en-GB";
    utterance.rate = 0.82;
    utterance.pitch = 1;
    utterance.onerror = () => setLessonError("朗读暂时不可用，请稍后再试。");
    window.speechSynthesis.speak(utterance);
  }

  function startLesson() {
    setTab("learn"); setTaskIndex(0); setSelected(""); setSubmission(null); setShowHint(false); setShowChineseHelp(false); setLessonError("");
  }

  async function submit() {
    if (!task || !selected || submission || submitting) return;
    setSubmitting(true); setLessonError("");
    try {
      const response = await fetch(`/api/learning/scenarios/${scenario!.id}/tasks/${task.id}/submit`, {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: "Bearer " + token },
        body: JSON.stringify({ answer: selected })
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "提交失败，请重试");
      setSubmission(body as Submission);
      const refreshed = await fetch("/api/learning/overview", { headers: { Authorization: "Bearer " + token } });
      if (refreshed.ok) setOverview(await refreshed.json() as Overview);
    } catch (error) {
      setLessonError(error instanceof Error ? error.message : "提交失败，请检查网络");
    } finally { setSubmitting(false); }
  }

  function next() {
    if (taskIndex < tasks.length - 1) {
      setTaskIndex(value => value + 1); setSelected(""); setSubmission(null); setShowHint(false); setShowChineseHelp(false);
    } else {
      setTab("growth"); setTaskIndex(0); setSelected(""); setSubmission(null); setShowChineseHelp(false);
    }
  }

  if (checkingSession) return <main className="auth-screen"><section className="auth-card"><div className="brand-mark">EJ</div><h1>English Journey</h1><p>正在恢复登录状态…</p></section></main>;
  if (!user && sessionError) return <main className="auth-screen"><section className="auth-card"><div className="brand-mark">EJ</div><h1>English Journey</h1><p className="auth-error" role="alert">{sessionError}</p><button className="primary-button" onClick={() => setSessionRetry(value => value + 1)}>重新检查登录状态</button><p className="muted-note">不会删除已保存的登录信息，也不需要重新输入密码。</p></section></main>;
  if (!user) return <main className="auth-screen"><section className="auth-card">
    <div className="brand-mark">EJ</div><p className="eyebrow">A NEW CHAPTER BEGINS</p><h1>English Journey</h1><p className="auth-subtitle">让英语学习，成为一段真实的旅程。</p>
    {authMode === "login" ? <><form onSubmit={handleLogin}><label>用户名<input value={loginName} onChange={event => setLoginName(event.target.value)} autoComplete="username" autoCapitalize="none" required /></label><label>密码<input type="password" value={loginPassword} onChange={event => setLoginPassword(event.target.value)} autoComplete="current-password" required /></label><button className="primary-button" disabled={authLoading}>{authLoading ? "正在登录…" : "登录 English Journey"}</button></form><p className="auth-subtitle" style={{textAlign:"center",marginTop:18}}>还没有账号？ <button type="button" className="text-button" onClick={() => { setAuthMode("register"); setAuthError(""); setAuthNotice(""); }}>注册新账号</button></p></> : <><h2 className="setup-title">创建学习账号</h2><p className="auth-subtitle">注册后即可开始你的 English Journey。新账号默认是普通学习者。</p><form onSubmit={handleRegister}><label>用户名<input value={registerName} onChange={event => setRegisterName(event.target.value)} autoComplete="username" autoCapitalize="none" minLength={3} maxLength={32} pattern="[A-Za-z0-9_-]+" required /></label><p className="muted-note">3–32 位，只能使用英文字母、数字、下划线或连字符。</p><label>设置密码<input type="password" value={registerPassword} onChange={event => setRegisterPassword(event.target.value)} autoComplete="new-password" minLength={10} maxLength={256} required /></label><label>再次输入密码<input type="password" value={registerConfirmation} onChange={event => setRegisterConfirmation(event.target.value)} autoComplete="new-password" minLength={10} maxLength={256} required /></label><button className="primary-button" disabled={authLoading}>{authLoading ? "正在创建账号…" : "注册 English Journey"}</button></form><p className="auth-subtitle" style={{textAlign:"center",marginTop:18}}>已经有账号？ <button type="button" className="text-button" onClick={() => { setAuthMode("login"); setAuthError(""); setAuthNotice(""); }}>返回登录</button></p></>}
    {authNotice && <p className="auth-notice" role="status">{authNotice}</p>}{authError && <p className="auth-error" role="alert">{authError}</p>}
  </section></main>;

  return <div className="journey-app">
    <header className="topbar">
      <div className="brand-mark">EJ</div><div className="brand-copy"><strong>English Journey</strong><span>让英语成为旅程</span></div><div className="top-spacer" />
    </header>

    {tab === "home" && <main className="page home-page">
      <section className="welcome-block"><p className="eyebrow">YOUR ENGLISH JOURNEY</p><h1>今天，想从哪里开始？</h1><p>一点点开口，一步步走向自然表达。</p></section>
      <button className="text-button" style={{marginBottom:14}} onClick={() => setTab("diagnostic")}>开始 / 重做英语水平诊断 <span className="ui-icon ui-icon-next" aria-hidden="true" /></button>
      {!hasDiagnostic && <section className="daily-card"><div className="daily-copy"><span className="pill">开始之前</span><h2>先了解你的英语起点</h2><p>完成一次简短诊断，Emma 才能更准确地安排适合你的学习路线。</p><div className="meta-row"><span>约 8 分钟</span><span>·</span><span>词汇 · 语法 · 阅读</span></div><button className="primary-button" onClick={() => setTab("diagnostic")}>开始水平诊断 <span className="ui-icon ui-icon-next" aria-hidden="true" /></button></div><div className="scene-art"><div className="sun-glow" /><div className="campus-line line-one" /><div className="campus-line line-two" /><div className="table-shape" /><span className="scene-caption">YOUR STARTING POINT</span></div></section>}
      <section className="daily-card" hidden={!hasDiagnostic}>
        <div className="daily-copy"><span className="pill">今日情境</span><h2>{scenario?.title ?? "正在准备今日情境"}</h2><p>{scenario?.summary ?? (lessonError || "Emma 正在为你准备今天的练习。")}</p><div className="meta-row"><span>约 {scenario?.estimated_minutes ?? 10} 分钟</span><span>·</span><span>{scenario?.skills?.map(skill => ({ speaking: "口语", listening: "听力", vocabulary: "词汇", grammar: "语法", reading: "阅读", writing: "写作", pronunciation: "发音" }[skill] || skill)).join(" · ")}</span></div><button className="primary-button" onClick={startLesson} disabled={!scenario}>开始这段情境 <span className="ui-icon ui-icon-next" aria-hidden="true" /></button></div>
        <div className="scene-art" aria-label="剑桥咖啡馆情境"><div className="sun-glow" /><div className="campus-line line-one" /><div className="campus-line line-two" /><div className="table-shape" /><span className="scene-caption">CAMBRIDGE · CAFÉ</span></div>
      </section>
      <section className="home-lower"><div className="section-heading"><div><p className="eyebrow">YOUR PROGRESS</p><h2>学习进展</h2></div><button className="text-button" onClick={() => setTab("growth")}>查看成长 <span className="ui-icon ui-icon-next" aria-hidden="true" /></button></div>
        <div className="progress-card"><div className="progress-ring" style={{ "--progress": progress + "%" } as CSSProperties}><span>{progress}%</span></div><div><strong>累计互动任务</strong><p>已完成 {completedCount} 个任务 · 正确 {overview?.correct_tasks ?? 0} 次</p><div className="progress-track"><i style={{ width: progress + "%" }} /></div></div></div>
        {studyPlan && <section className="task-card"><div className="task-top"><span className="pill">EMMA 的自适应学习计划</span><span className="task-count">{studyPlan.daily_goal_minutes} 分钟 / 天</span></div><h2>当前起点 {studyPlan.estimated_level}</h2><p className="task-chinese">优先加强：{studyPlan.priority_skills.slice(0,2).map(item=>item.label_zh).join("、")}</p><div className="answer-list">{studyPlan.daily_blocks.map((block,index)=><div className="setting-card" key={index}><div><strong>{block.focus}</strong><span>{block.skills.map(skill=>(skillLabels[skill] || skill)).join(" · ")}</span></div><strong>{block.minutes} 分钟</strong></div>)}</div><p className="muted-note">{studyPlan.note_zh}</p></section>}
        <div className="encouragement"><img src="/assets/emma-avatar.jpg" alt="Emma" /><p><strong>Emma</strong><span>准备好了吗？我们一起开始今天的练习。</span></p><span className="sparkle">✦</span></div>
      </section>
    </main>}

    {tab === "diagnostic" && <Diagnostic token={token} onBack={(completed) => { if (completed) {
      setHasDiagnostic(true);
      const headers = { Authorization: "Bearer " + token };
      fetch("/api/learning/plan", { headers }).then(response => response.ok ? response.json() : null).then(value => { if (value) setStudyPlan(value as StudyPlan); }).catch(() => {});
      fetch("/api/learning/scenarios/today", { headers }).then(response => response.ok ? response.json() : null).then(value => { if (value) setScenario(value as Scenario); }).catch(() => {});
    } setTab("home"); }} />}

    {tab === "learn" && <main className="page lesson-page">
      <div className="lesson-heading"><button className="back-button" onClick={() => setTab("home")} aria-label="返回首页"><span className="ui-icon ui-icon-back" aria-hidden="true" /></button><div><span className="eyebrow">情境学习 · CAMBRIDGE</span><strong>{scenario?.title ?? "今日情境"}</strong></div><span className="task-count">{task ? taskIndex + 1 : 0} / {tasks.length}</span></div>
      <div className="lesson-progress"><i style={{ width: (tasks.length ? ((taskIndex + (submission ? 1 : 0)) / tasks.length * 100) : 0) + "%" }} /></div>
      <section className="dialogue-scene"><div className="scene-topline"><span>CAMBRIDGE · {scenario?.title ?? "情境对话"}</span><span>第 {taskIndex + 1} 段对话</span></div>
        {currentDialogue.map((line, index) => line.speaker === "emma" ? (
          <div className="dialogue-row emma-row" key={index}><img src="/assets/emma-avatar.jpg" alt="Emma" /><div className="bubble-wrap"><span className="speaker">EMMA</span><div className="speech-bubble"><p>{renderWordText(line.text, line.translation_zh)}</p><small hidden={!showChineseHelp}>{line.translation_zh}</small><button className="text-button" onClick={() => speakEnglish(line.text, "emma")}>▶ 听 Emma 说</button></div></div></div>
        ) : (
          <div className="dialogue-row leon-row" key={index}><div className="bubble-wrap"><span className="speaker">LEON</span><div className="speech-bubble learner-bubble"><p>{renderWordText(line.text, line.translation_zh)}</p><small hidden={!showChineseHelp}>{line.translation_zh}</small><button className="text-button" onClick={() => speakEnglish(line.text, "leon")}>▶ 听 Leon 说</button></div></div><img src="/assets/leon-avatar.jpg" alt="Leon" /></div>
        ))}
      </section>
      <section className="task-card">
        {task ? <><div className="task-top"><span className="task-kind">{task.kind === "single_choice" ? "互动选择" : task.kind}</span><div className="task-tools"><button className="hint-button" aria-expanded={showHint} onClick={() => setShowHint(value => !value)}><span className="ui-icon ui-icon-expand" aria-hidden="true" />{showHint ? "收起提示" : "给我一点提示"}</button><button className="hint-button" onClick={() => setShowChineseHelp(value => !value)}>{showChineseHelp ? "隐藏中文辅助" : "需要中文辅助？"}</button></div></div>
          <h2>{renderWordText(task.prompt, task.instruction_zh)}</h2>{showChineseHelp && <p className="task-chinese chinese-help">{task.instruction_zh}</p>}{task.skill === "listening" && <button className="text-button" onClick={() => speakEnglish((task as Task & {audio_text?:string}).audio_text || task.prompt)}>▶ 听一听</button>}
          {showHint && <div className="hint-panel">先读懂情境，再选择你在真实交流中会说的表达。</div>}
          {task.kind === "short_text" ? <label className="writing-answer"><span>你的英文表达</span><textarea value={selected} onChange={event => setSelected(event.target.value)} placeholder="在这里输入你的英文句子…" rows={3} disabled={Boolean(submission) || submitting} /></label> : <div className="answer-list">{(task.options ?? []).map((option, index) => <button key={option.id} className={"answer-option" + (selected === option.id ? " selected" : "") + (submission && option.id === submission.correct_option_id ? " answer-correct" : "") + (submission && selected === option.id && !isCorrect ? " answer-wrong" : "")} onClick={() => !submission && setSelected(option.id)} disabled={Boolean(submission) || submitting}><span className="option-letter">{String.fromCharCode(65 + index)}</span><span>{option.text}</span>{submission && option.id === submission.correct_option_id && <span className="answer-mark">✓</span>}</button>)}</div>}
          {selected && !submission && <p className="selection-note" role="status">已选择一个答案。点击「确认答案」，Emma 会告诉你结果。</p>}{submission && <div className={"feedback " + (isCorrect ? "feedback-good" : "feedback-retry")} role="status"><strong>{isCorrect ? "回答正确，做得好！" : "这次没有选对，看看正确表达，再试着记住它。"}</strong><p>{submission.feedback_zh}</p></div>}
          <button className="primary-button task-submit" onClick={submission ? next : submit} disabled={!selected || submitting}>{submitting ? "正在提交…" : submission ? (taskIndex === tasks.length - 1 ? "完成本次情境" : <><span className="ui-icon ui-icon-next" aria-hidden="true" />继续下一步</>) : <><span className="ui-icon ui-icon-confirm" aria-hidden="true" />确认答案</>}</button>
        </> : <p className="task-chinese">{lessonError || "正在加载学习内容…"}</p>}
        {lessonError && <p className="auth-error" role="alert">{lessonError}</p>}
      </section>
      {lookup && <div className="lookup-backdrop" onClick={() => setLookup(null)}><section className="lookup-card" onClick={event => event.stopPropagation()}><button className="lookup-close" onClick={() => setLookup(null)} aria-label="关闭单词卡片"><span className="ui-icon ui-icon-cancel" aria-hidden="true" /></button><span className="eyebrow">单词卡片</span><h2>{lookup.word}</h2><p className="phonetic">{lookup.phonetic}</p><p>{lookup.meaning}</p>{lookup.lookup_count > 0 && <p className="lookup-note">已查询 {lookup.lookup_count} 次 · 已加入待复习词汇</p>}<span className="lookup-note">点击关闭，继续情境</span></section></div>}
    </main>}

    {tab === "growth" && <main className="page simple-page"><p className="eyebrow">YOUR GROWTH</p><h1>每一次练习，都是进步。</h1>
      {studyPlan && <section className="task-card"><span className="pill">你的动态学习路线</span><h2>初始综合参考 {studyPlan.estimated_level}</h2><p className="task-chinese">七项能力分别评估，强项不会掩盖薄弱项。选择一项能力，开始有针对性的强化。</p><div className="answer-list">{studyPlan.daily_blocks.map((block,index)=><div className="setting-card" key={index}><div><strong>{block.focus}</strong><span>{block.skills.map(skill=>(skillLabels[skill] || skill)).join(" · ")}</span></div><strong>{block.minutes} 分钟</strong></div>)}</div><p className="muted-note">{studyPlan.note_zh}</p></section>}
      <section className="progress-card"><div className="progress-ring" style={{ "--progress": progress + "%" } as CSSProperties}><span>{progress}%</span></div><div><strong>故事情境学习记录</strong><p>已完成 {completedCount} 个互动任务 · 正确 {overview?.correct_tasks ?? 0} 次</p><div className="progress-track"><i style={{ width: progress + "%" }} /></div></div></section>
      {reviewWords.length > 0 && <section className="task-card"><span className="pill">你的待复习词汇</span><h2>{reviewWords.length} 个需要巩固的词</h2><div className="answer-list">{reviewWords.slice(0,12).map(item => <button className="answer-option" key={item.word} onClick={() => openWord(item.word, item.contexts.join("；"))}><span><strong>{item.word}</strong><small style={{display:"block",color:"#8b969c",marginTop:3}}>{item.phonetic} · 查询 {item.lookup_count} 次</small></span><span>{item.meaning}</span></button>)}</div></section>}
      <p className="muted-note">专项练习不是孤立刷题：完成后回到新的故事情境，系统再观察你能否自然运用。</p><button className="primary-button" onClick={startLesson} disabled={!scenario}>继续故事情境 <span className="ui-icon ui-icon-next" aria-hidden="true" /></button></main>}

    {tab === "practice" && <main className="page simple-page"><p className="eyebrow">PRACTICE STUDIO</p><h1>把学到的，练成自己的。</h1>
      <section className="task-card skill-practice-section"><div className="task-top"><span className="pill">七项能力 · 独立成长</span><span className="task-count">专项强化</span></div><h2>今天想加强哪一项？</h2><p className="task-chinese">系统会根据每项能力自己的练习证据调整难度。证据不足时先从基础开始。</p>
        <div className="skill-grid">{["vocabulary","grammar","listening","speaking","reading","writing","pronunciation"].map(skill => { const item = skillProgress.find(entry => entry.skill === skill); return <button key={skill} className={"skill-tile" + (focusedSkill === skill ? " selected" : "")} onClick={() => loadFocusedPractice(skill)}><strong>{skillLabels[skill]}</strong><span>{item?.estimated_level ?? "待评估"}</span><small>{item?.status_zh ?? "等待练习证据"}</small></button>; })}</div>
        {focusedLoading && <p className="task-chinese">Emma 正在准备这项专项练习…</p>}
        {focusedError && <p className="auth-error" role="alert">{focusedError}</p>}
        {focusedPractice && <div className="focused-practice"><div className="task-top"><span className="task-kind">{focusedPractice.skill_zh}专项</span><span className="task-count">{focusedPractice.level}</span></div><h3>{focusedPractice.item.prompt}</h3>{focusedPractice.mastery.measurement_note_zh && <p className="muted-note">{focusedPractice.mastery.measurement_note_zh}</p>}
          {focusedPractice.item.audio_text && <button className="text-button" onClick={() => speakEnglish(focusedPractice.item.audio_text!)}>▶ 听一听</button>}
          {focusedPractice.item.kind === "write_text" ? <textarea className="focused-textarea" value={focusedAnswer} onChange={event => setFocusedAnswer(event.target.value)} placeholder="用英文写下你的表达…" disabled={Boolean(focusedResult)} /> : focusedPractice.item.kind === "repeat" ? <button className={"answer-option" + (focusedAnswer ? " selected" : "")} onClick={() => { speakEnglish(focusedPractice.item.audio_text || ""); setFocusedAnswer("completed"); }} disabled={Boolean(focusedResult)}>▶ 我已经跟读完成</button> : <div className="answer-list">{(focusedPractice.item.options ?? []).map(option => <button key={option} aria-pressed={focusedAnswer === option} className={"answer-option" + (focusedAnswer === option ? " selected" : "")} onClick={() => !focusedResult && setFocusedAnswer(option)} disabled={Boolean(focusedResult)}>{option}</button>)}</div>}{focusedAnswer && !focusedResult && <p className="selection-note" role="status">已记录你的选择。提交后，Emma 会给出结果和解释。</p>}
          {focusedResult && <div className={"feedback " + (focusedResult.correct ? "feedback-good" : "feedback-retry")} role="status"><strong>{focusedResult.correct ? "这一步完成得不错！" : "这次没有选对，别着急。"}</strong><p>{focusedResult.feedback_zh}</p>{!focusedResult.correct && focusedResult.correct_answer && <p className="answer-reveal"><strong>参考表达：</strong>{focusedResult.correct_answer}</p>}<p>{focusedResult.next_step_zh}</p></div>}
          <button className="primary-button task-submit" onClick={focusedResult ? (focusedResult.correct ? returnToStoryAfterPractice : () => { setFocusedResult(null); setFocusedAnswer(""); }) : submitFocusedPractice} disabled={focusedLoading || (!focusedResult && !focusedAnswer)}>{focusedLoading ? "正在提交…" : focusedResult ? (focusedResult.correct ? <><span className="ui-icon ui-icon-next" aria-hidden="true" />进入新故事情境</> : "再试一次") : <><span className="ui-icon ui-icon-confirm" aria-hidden="true" />提交专项练习</>}</button>
        </div>}
      </section>
    </main>}

    {tab === "me" && <main className="page simple-page">{user?.role === "super_admin" && <section className="password-card admin-users-card">
  <div className="admin-users-entry-copy"><h2>用户管理</h2><p>管理普通用户与二级管理员账号。Leon 最高管理员账号受到保护。</p></div>
  <button type="button" className="admin-users-open-button" onClick={() => { setAdminUserSearch(""); setShowAdminUsersModal(true); }}>用户列表 <span>{adminUsers.length} 个账号</span></button>
</section>}<p className="eyebrow">YOUR SPACE</p><h1>我的旅程</h1><section className="setting-card"><div><strong>每日学习目标</strong><span>按自己的节奏，稳步前进</span></div><select value={goalMinutes} onChange={event => saveDailyGoal(Number(event.target.value))}><option value={30}>30 分钟</option><option value={45}>45 分钟</option><option value={60}>60 分钟</option><option value={90}>90 分钟</option></select></section><p className="muted-note">当前每日目标：{goalMinutes} 分钟。</p><section className="setting-card account-security-card"><div><strong>账号安全</strong><span>管理当前账号的登录状态与密码</span></div><div className="account-security-actions"><button type="button" className="logout-button" onClick={() => setShowLogoutConfirm(true)}>退出登录</button><button type="button" className="text-button" onClick={() => { setPasswordError(""); setCurrentPassword(""); setNewPassword(""); setConfirmNewPassword(""); setShowChangePasswordModal(true); }}>修改密码</button></div></section></main>}

    {showAdminUsersModal && user?.role === "super_admin" && <div className="admin-modal-backdrop" role="dialog" aria-modal="true" aria-labelledby="admin-users-modal-title" onClick={() => setShowAdminUsersModal(false)}>
      <section className="admin-users-modal" onClick={event => event.stopPropagation()}>
        <button type="button" className="lookup-close" aria-label="关闭用户列表" onClick={() => setShowAdminUsersModal(false)}><span className="ui-icon ui-icon-cancel" aria-hidden="true" /></button>
        <p className="eyebrow">SUPER ADMIN</p><h2 id="admin-users-modal-title">用户列表</h2><p className="admin-modal-description">搜索用户名，或从下拉列表中选择要管理的账号。</p>
        {adminUsersError && <p className="auth-error" role="alert">{adminUsersError}</p>}{newAccountNotice && <p className="auth-notice" role="status">{newAccountNotice}</p>}
        <label className="admin-user-search">搜索账号<input type="search" value={adminUserSearch} onChange={event => setAdminUserSearch(event.target.value)} placeholder="输入用户名筛选…" autoCapitalize="none" /></label>
        <label className="admin-user-picker">选择用户<select value={selectedAdminUserId ?? ""} onChange={event => setSelectedAdminUserId(event.target.value ? Number(event.target.value) : null)}>
          <option value="">请选择一个账号…</option>{adminUsers.filter(account => account.username.toLocaleLowerCase().includes(adminUserSearch.trim().toLocaleLowerCase())).map(account => <option key={account.id} value={account.id}>{account.username} · {account.role === "super_admin" ? "最高管理员（受保护）" : account.role === "admin" ? "二级管理员" : "普通用户"}</option>)}
        </select></label>
        {adminUsersLoading && <p className="muted-note">正在加载账号列表…</p>}
        {!adminUsersLoading && adminUsers.filter(account => account.username.toLocaleLowerCase().includes(adminUserSearch.trim().toLocaleLowerCase())).length === 0 && <p className="muted-note">没有找到匹配的账号。</p>}
        {selectedAdminUserId !== null && (() => { const account = adminUsers.find(item => item.id === selectedAdminUserId); if (!account) return null; const protectedAccount = account.role === "super_admin" || account.username.toLocaleLowerCase() === "leon"; return <div className="admin-selected-user">
          <div className="admin-selected-user-heading"><strong>{account.username}</strong><span>{account.role === "super_admin" ? "最高管理员" : account.role === "admin" ? "二级管理员" : "普通用户"} · {account.is_active ? "正常" : "已停用"}</span></div>
          {protectedAccount ? <p className="admin-protected-note">这是最高管理员账号，不能修改角色、性别、密码或删除。</p> : <div className="admin-selected-actions">
            <label className="admin-gender-control">性别<select value={account.gender ?? "unspecified"} onChange={event => void updateManagedUserGender(account.id, event.target.value as Gender)}><option value="unspecified">未设置</option><option value="male">男</option><option value="female">女</option></select></label>
            <button type="button" className="text-button" onClick={() => void updateManagedUser(account.id,{role:account.role === "admin" ? "learner" : "admin"})}>{account.role === "admin" ? "设为普通用户" : "设为二级管理员"}</button>
            <button type="button" className="text-button" onClick={() => { setResetPasswordUserId(resetPasswordUserId === account.id ? null : account.id); setResetPasswordValue(""); setResetPasswordConfirm(""); setAdminUsersError(""); }}>重置密码</button>
            <button type="button" className="text-button" onClick={() => void updateManagedUser(account.id,{active:!account.is_active})}>{account.is_active ? "停用账号" : "启用账号"}</button>
            <button type="button" className="text-button admin-delete-button" onClick={() => void deleteManagedUser(account)}>删除用户</button>
            {resetPasswordUserId === account.id && <form className="admin-reset-password-form" onSubmit={event => { event.preventDefault(); void resetManagedUserPassword(account.id); }}>
              <label>新密码<input type="password" value={resetPasswordValue} onChange={event => setResetPasswordValue(event.target.value)} minLength={10} maxLength={256} autoComplete="new-password" required /></label>
              <label>确认新密码<input type="password" value={resetPasswordConfirm} onChange={event => setResetPasswordConfirm(event.target.value)} minLength={10} maxLength={256} autoComplete="new-password" required /></label>
              <button type="submit" className="text-button" disabled={resetPasswordLoading}>{resetPasswordLoading ? "正在重置…" : "确认重置密码"}</button>
              <button type="button" className="text-button" onClick={() => { setResetPasswordUserId(null); setResetPasswordValue(""); setResetPasswordConfirm(""); }}>取消</button>
            </form>}
          </div>}
        </div>; })()}
        <div className="admin-modal-footer"><button type="button" className="text-button" onClick={() => setShowAdminUsersModal(false)}>关闭</button></div>
      </section>
    </div>}
    {user && user.gender === "unspecified" && <div className="protagonist-backdrop" role="dialog" aria-modal="true" aria-labelledby="gender-title"><section className="protagonist-card"><p className="eyebrow">YOUR PROFILE</p><h2 id="gender-title">先选择你的性别</h2><p className="protagonist-description">这是开始 English Journey 前需要完成的个人资料设置，选择后会保存在账号中。</p><div className="protagonist-options"><button type="button" className="protagonist-option" disabled={genderSaving} onClick={() => void saveGender("male")}><strong>男</strong></button><button type="button" className="protagonist-option" disabled={genderSaving} onClick={() => void saveGender("female")}><strong>女</strong></button></div>{genderSaving && <p className="muted-note">正在保存…</p>}{genderError && <p className="auth-error" role="alert">{genderError}</p>}</section></div>}
    {user && user.gender !== "unspecified" && profilePreferencesLoaded && !storyProtagonist && <div className="protagonist-backdrop" role="dialog" aria-modal="true" aria-labelledby="protagonist-title"><section className="protagonist-card"><p className="eyebrow">YOUR STORY</p>{!protagonistConfirm ? <><h2 id="protagonist-title">选择这段旅程的故事主角</h2><p className="protagonist-description">这项选择会保存在你的账号中，并在 Mac 和 iPhone 上保持一致。</p><div className="protagonist-options"><button type="button" className={"protagonist-option" + (protagonistChoice === "leon" ? " selected" : "")} onClick={() => { setProtagonistChoice("leon"); setProtagonistError(""); }}><img src="/assets/leon-avatar.jpg" alt="Leon" /><strong>Leon</strong><span>以 Leon 作为故事主角</span></button><button type="button" className={"protagonist-option" + (protagonistChoice === "emma" ? " selected" : "")} onClick={() => { setProtagonistChoice("emma"); setProtagonistError(""); }}><img src="/assets/emma-avatar.jpg" alt="Emma" /><strong>Emma</strong><span>以 Emma 作为故事主角</span></button></div><button className="primary-button protagonist-action" disabled={!protagonistChoice} onClick={() => setProtagonistConfirm(true)}>确认选择 <span className="ui-icon ui-icon-next" aria-hidden="true" /></button></> : <><h2 id="protagonist-title">确定选择 {protagonistChoice === "leon" ? "Leon" : "Emma"} 吗？</h2><p className="protagonist-description">确认后，这将成为你的永久故事主角。「我的」导航头像也会随之切换，并在其他设备登录时保持一致。</p><div className="protagonist-confirm-actions"><button className="text-button" onClick={() => setProtagonistConfirm(false)} disabled={protagonistSaving}>返回修改</button><button className="primary-button" onClick={saveStoryProtagonist} disabled={protagonistSaving}>{protagonistSaving ? "正在保存…" : "确定，开始旅程"}</button></div></>}{protagonistError && <p className="auth-error" role="alert">{protagonistError}</p>}</section></div>}
    {showLogoutConfirm && <div className="protagonist-backdrop" role="dialog" aria-modal="true" aria-labelledby="logout-confirm-title" onClick={() => setShowLogoutConfirm(false)}><section className="password-card" style={{ width: "min(100%, 400px)", marginTop: 0, position: "relative" }} onClick={event => event.stopPropagation()}><h2 id="logout-confirm-title">是否退出</h2><div className="protagonist-confirm-actions"><button type="button" className="primary-button" onClick={() => { setShowLogoutConfirm(false); void handleLogout(); }}>确认退出</button><button type="button" className="primary-button" onClick={() => setShowLogoutConfirm(false)}>取消退出</button></div></section></div>}
    {showChangePasswordModal && <div className="protagonist-backdrop" role="dialog" aria-modal="true" aria-labelledby="change-password-title" onClick={() => !passwordLoading && setShowChangePasswordModal(false)}><section className="password-card" style={{ width: "min(100%, 440px)", marginTop: 0, position: "relative" }} onClick={event => event.stopPropagation()}><button type="button" className="lookup-close" aria-label="关闭修改密码窗口" onClick={() => setShowChangePasswordModal(false)} disabled={passwordLoading}><span className="ui-icon ui-icon-cancel" aria-hidden="true" /></button><h2 id="change-password-title">修改密码</h2><p>请输入当前密码，并设置至少 10 位的新密码。修改成功后需要重新登录。</p><form onSubmit={handleChangePassword}><label>当前密码<input type="password" value={currentPassword} onChange={event => setCurrentPassword(event.target.value)} autoComplete="current-password" required /></label><label>新密码<input type="password" value={newPassword} onChange={event => setNewPassword(event.target.value)} autoComplete="new-password" minLength={10} required /></label><label>再次输入新密码<input type="password" value={confirmNewPassword} onChange={event => setConfirmNewPassword(event.target.value)} autoComplete="new-password" minLength={10} required /></label>{passwordError && <p className="auth-error" role="alert">{passwordError}</p>}<button className="primary-button" disabled={passwordLoading}>{passwordLoading ? "正在修改…" : "确认修改密码"}</button></form></section></div>}
    <nav className="bottom-nav" aria-label="主导航"><button className={"nav-image-button nav-learn" + (tab === "home" || tab === "learn" || tab === "diagnostic" ? " active" : "")} onClick={() => setTab("home")} aria-label="首页"><span className="nav-image" aria-hidden="true" /></button><button className={"nav-image-button nav-practice" + (tab === "practice" ? " active" : "")} onClick={() => setTab("practice")} aria-label="练习"><span className="nav-image" aria-hidden="true" /></button><button className={"nav-image-button nav-growth" + (tab === "growth" ? " active" : "")} onClick={() => setTab("growth")} aria-label="成长"><span className="nav-image" aria-hidden="true" /></button><button className={"nav-image-button nav-me" + (tab === "me" ? " active" : "")} onClick={() => setTab("me")} aria-label="我的"><span className="nav-image" aria-hidden="true">{storyProtagonist && <img src={storyProtagonist === "leon" ? "/assets/leon-nav-avatar-front.jpg" : "/assets/emma-nav-avatar-front.jpg"} alt={storyProtagonist === "leon" ? "Leon" : "Emma"} />}</span></button></nav>
  </div>;
}