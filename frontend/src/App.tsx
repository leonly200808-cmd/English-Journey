import Diagnostic from "./Diagnostic";
import { useEffect, useState, type CSSProperties, type FormEvent } from "react";

type Tab = "home" | "learn" | "growth" | "me" | "diagnostic";
type User = { id: number; username: string; role: string; is_active: boolean };
type StoryIdentity = { gender: "male" | "female"; protagonist: "leon" | "emma"; companion: "emma" | "leon"; confirmed_at: string };
type Option = { id: string; text: string };
type Character = "emma" | "leon" | "venus" | "clara";
type DialogueLine = { speaker: Character; text: string; translation_zh: string };
type Task = { id: string; kind: string; skill: string; prompt: string; instruction_zh: string; options?: Option[] };
type Scenario = { id: string; title: string; summary: string; estimated_minutes: number; skills: string[]; dialogues: DialogueLine[][]; tasks: Task[] };
type Submission = { correct: boolean; correct_option_id: string; feedback_zh: string };
type Overview = { completed_tasks: number; correct_tasks: number; total_attempts: number; evidence: Array<{ task_id: string; scenario_id: string; correct: boolean }> };
type StudyPlan = { daily_goal_minutes: number; estimated_level: string; priority_skills: Array<{skill:string;label_zh:string;estimated_accuracy:number;evidence_count:number;basis:string}>; daily_blocks: Array<{minutes:number;focus:string;skills:string[]}>; adaptive:boolean; note_zh:string };
const characterProfiles: Record<Character, { name: string; avatar: string }> = {
  emma: { name: "Emma", avatar: "/assets/emma-avatar.jpg" },
  leon: { name: "Leon", avatar: "/assets/leon-avatar.jpg" },
  venus: { name: "Venus", avatar: "/assets/venus-avatar.jpg" },
  clara: { name: "Clara", avatar: "/assets/clara-avatar.jpg" },
};
const skillLabels: Record<string, string> = { speaking: "口语", listening: "听力", vocabulary: "词汇", grammar: "语法", reading: "阅读", writing: "写作", pronunciation: "发音" };
type WordCard = { word: string; phonetic: string; meaning: string; lookup_count: number; added_to_review?: boolean; is_mastered?: boolean };
type ReviewWord = { word: string; phonetic: string; meaning: string; lookup_count: number; contexts: string[]; due: boolean; is_mastered: boolean; correct_streak: number; review_attempts: number; next_review_at: string | null };
type SkillProgress = { skill: string; label_zh: string; estimated_level: string; accuracy: number | null; evidence_count: number; practice_attempts: number; status_zh: string; measurement_note_zh?: string };
type FocusedPractice = { skill: string; skill_zh: string; level: string; item: { id: string; kind: string; prompt: string; options?: string[]; audio_text?: string }; mastery: SkillProgress };
type FocusedResult = { correct: boolean; feedback_zh: string; correct_answer: string; mastery: SkillProgress; next_step_zh: string };

export default function App() {
  const [token, setToken] = useState(() => localStorage.getItem("ej_token") || "");
  const [user, setUser] = useState<User | null>(null);
  const [identity, setIdentity] = useState<StoryIdentity | null>(null);
  const [identityLoading, setIdentityLoading] = useState(false);
  const [identityGender, setIdentityGender] = useState<"male" | "female" | "">("");
  const [identityConfirmStep, setIdentityConfirmStep] = useState(false);
  const [identitySaving, setIdentitySaving] = useState(false);
  const [identityError, setIdentityError] = useState("");
  const [loginName, setLoginName] = useState("Leon");
  const [loginPassword, setLoginPassword] = useState("");
  const [setupPassword, setSetupPassword] = useState("");
  const [setupConfirmation, setSetupConfirmation] = useState("");
  const [setupRequired, setSetupRequired] = useState(false);
  const [setupChecking, setSetupChecking] = useState(true);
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
  const [reviewBusyWord, setReviewBusyWord] = useState("");
  const [reviewMessage, setReviewMessage] = useState("");
  const [showHint, setShowHint] = useState(false);
  const [showChineseHelp, setShowChineseHelp] = useState(false);
  const [goalMinutes, setGoalMinutes] = useState(60);
  const [hasDiagnostic, setHasDiagnostic] = useState(false);
  const [studyPlan, setStudyPlan] = useState<StudyPlan | null>(null);
  const [skillProgress, setSkillProgress] = useState<SkillProgress[]>([]);
  const [focusedSkill, setFocusedSkill] = useState("");
  const [focusedPractice, setFocusedPractice] = useState<FocusedPractice | null>(null);
  const [focusedAnswer, setFocusedAnswer] = useState("");
  const [focusedResult, setFocusedResult] = useState<FocusedResult | null>(null);
  const [focusedLoading, setFocusedLoading] = useState(false);
  const [focusedError, setFocusedError] = useState("");

  useEffect(() => {
    if (token) { setSetupChecking(false); return; }
    let active = true;
    fetch("/api/auth/setup-status")
      .then(response => response.ok ? response.json() : Promise.reject(new Error("无法检查首次初始化状态")))
      .then(value => { if (active) setSetupRequired(Boolean(value.setup_required)); })
      .catch(() => { if (active) setAuthError("暂时无法连接 English Journey 服务，请确认 Mac 上的应用已启动。"); })
      .finally(() => { if (active) setSetupChecking(false); });
    return () => { active = false; };
  }, [token]);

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
          setSessionError("");
        } else {
          setSessionError("暂时无法验证登录状态。你的登录信息已保留，请确认 Mac 上的 English Journey 服务已启动后重试。");
        }
      })
      .finally(() => { if (active) setCheckingSession(false); });
    return () => { active = false; };
  }, [token, sessionRetry]);

  useEffect(() => {
    if (!token || !user) { setIdentity(null); setIdentityLoading(false); return; }
    let active = true;
    setIdentityLoading(true);
    fetch("/api/profile/identity", { headers: { Authorization: "Bearer " + token } })
      .then(async response => {
        const body = await response.json().catch(() => null);
        if (!response.ok) throw new Error(body?.detail || "无法读取故事主角设置");
        return body as StoryIdentity | null;
      })
      .then(value => { if (active) { setIdentity(value); setIdentityError(""); } })
      .catch(error => { if (active) setIdentityError(error instanceof Error ? error.message : "主角设置加载失败"); })
      .finally(() => { if (active) setIdentityLoading(false); });
    return () => { active = false; };
  }, [token, user]);

  useEffect(() => {
    if (!token || !user || !identity) return;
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
    fetch("/api/profile/preferences", { headers: { Authorization: "Bearer " + token } })
      .then(response => response.ok ? response.json() : null)
      .then(value => { if (value?.daily_goal_minutes) setGoalMinutes(value.daily_goal_minutes); })
      .catch(() => {});
  }, [token, user]);

  useEffect(() => {
    if (!token || !user) return;
    fetch("/api/learning/review", { headers: { Authorization: "Bearer " + token } })
      .then(response => response.ok ? response.json() : null)
      .then(value => setReviewWords(value?.items ?? []))
      .catch(() => setReviewWords([]));
  }, [token, user]);

  useEffect(() => {
    if (!token || !user || tab !== "growth") return;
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

  async function confirmStoryIdentity() {
    if (!identityGender || identitySaving) return;
    setIdentitySaving(true);
    setIdentityError("");
    try {
      const response = await fetch("/api/profile/identity", {
        method: "PUT",
        headers: { "Content-Type": "application/json", Authorization: "Bearer " + token },
        body: JSON.stringify({ gender: identityGender, confirmed: true })
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "保存主角身份失败");
      setIdentity(body as StoryIdentity);
      setIdentityConfirmStep(false);
    } catch (error) {
      setIdentityError(error instanceof Error ? error.message : "保存失败，请重试");
    } finally {
      setIdentitySaving(false);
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

  async function handleBootstrap(event: FormEvent) {
    event.preventDefault(); setAuthLoading(true); setAuthError("");
    try {
      const response = await fetch("/api/auth/bootstrap", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ password: setupPassword, confirmation: setupConfirmation })
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "首次初始化失败");
      localStorage.setItem("ej_token", body.access_token);
      setToken(body.access_token); setUser(body.user);
      setSetupPassword(""); setSetupConfirmation(""); setSetupRequired(false);
    } catch (error) {
      setAuthError(error instanceof Error ? error.message : "初始化失败，请重试");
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
    localStorage.removeItem("ej_token"); setToken(""); setUser(null); setScenario(null); setOverview(null); setTab("home");
  }

  const task = scenario?.tasks[taskIndex];
  const tasks = scenario?.tasks ?? [];
  const currentDialogue = scenario?.dialogues?.[taskIndex] ?? [];
  const completedCount = scenario ? new Set((overview?.evidence ?? []).filter(item => item.scenario_id === scenario.id).map(item => item.task_id)).size : 0;
  const progress = tasks.length ? Math.min(100, Math.round((completedCount / tasks.length) * 100)) : 0;
  const isCorrect = submission?.correct === true;

  async function submitVocabularyReview(word: string, correct: boolean) {
    if (reviewBusyWord) return;
    setReviewBusyWord(word);
    setReviewMessage("");
    try {
      const response = await fetch(`/api/learning/review/${encodeURIComponent(word)}/submit`, {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: "Bearer " + token },
        body: JSON.stringify({ correct })
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "复习记录暂时无法保存");
      const queueResponse = await fetch("/api/learning/review", { headers: { Authorization: "Bearer " + token } });
      if (queueResponse.ok) {
        const queue = await queueResponse.json();
        setReviewWords(queue.items ?? []);
      }
      setReviewMessage(body.message_zh || "复习已记录。");
    } catch (error) {
      setReviewMessage(error instanceof Error ? error.message : "复习记录失败，请稍后再试。");
    } finally {
      setReviewBusyWord("");
    }
  }

  async function openWord(word: string, context: string) {
    const normalized = word.toLowerCase();
    setLookup({ word: normalized, phonetic: "", meaning: "正在查询词义…", lookup_count: 0 });
    if ("speechSynthesis" in window) {
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(normalized);
      utterance.lang = "en-US";
      utterance.rate = 0.78;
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

  // Temporary browser speech fallback. Distinct character voices remain pending local audition and approval.
  function speakEnglish(text: string, _speaker?: Character) {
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

  if (checkingSession || setupChecking) return <main className="auth-screen"><section className="auth-card"><div className="brand-mark">EJ</div><h1>English Journey</h1><p>正在恢复登录状态…</p></section></main>;
  if (!user && sessionError) return <main className="auth-screen"><section className="auth-card"><div className="brand-mark">EJ</div><h1>English Journey</h1><p className="auth-error" role="alert">{sessionError}</p><button className="primary-button" onClick={() => setSessionRetry(value => value + 1)}>重新检查登录状态</button><p className="muted-note">不会删除已保存的登录信息，也不需要重新输入密码。</p></section></main>;
  if (!user) return <main className="auth-screen"><section className="auth-card">
    <div className="brand-mark">EJ</div><p className="eyebrow">A NEW CHAPTER BEGINS</p><h1>English Journey</h1><p className="auth-subtitle">让英语学习，成为一段真实的旅程。</p>
    {setupRequired ? <><h2 className="setup-title">首次初始化</h2><p className="auth-subtitle">在这台 Mac 上创建唯一的 Leon 最高管理员账号。用户名固定为 Leon，密码由你确认后安全加密保存。</p><form onSubmit={handleBootstrap}><label>管理员用户名<input value="Leon" readOnly /></label><label>设置初始密码<input type="password" value={setupPassword} onChange={event => setSetupPassword(event.target.value)} autoComplete="new-password" minLength={10} required /></label><label>再次输入密码<input type="password" value={setupConfirmation} onChange={event => setSetupConfirmation(event.target.value)} autoComplete="new-password" minLength={10} required /></label><button className="primary-button" disabled={authLoading}>{authLoading ? "正在初始化…" : "创建 Leon 管理员账号"}</button></form><p className="muted-note">为保护最高管理员账号，首次初始化只允许在运行服务的 Mac 本机浏览器进行。</p></> : <form onSubmit={handleLogin}><label>用户名<input value={loginName} onChange={event => setLoginName(event.target.value)} autoComplete="username" autoCapitalize="none" required /></label><label>密码<input type="password" value={loginPassword} onChange={event => setLoginPassword(event.target.value)} autoComplete="current-password" required /></label><button className="primary-button" disabled={authLoading}>{authLoading ? "正在登录…" : "登录 English Journey"}</button></form>}
    {authError && <p className="auth-error" role="alert">{authError}</p>}
  </section></main>;

  if (user && identityLoading) return <main className="auth-screen"><section className="auth-card"><div className="brand-mark">EJ</div><h1>English Journey</h1><p>正在读取你的故事身份…</p></section></main>;

  if (user && !identity) return <main className="auth-screen identity-screen"><section className="auth-card identity-card">
    <div className="brand-mark">EJ</div><p className="eyebrow">YOUR STORY, YOUR CHOICE</p><h1>选择故事主角</h1>
    {!identityConfirmStep ? <>
      <p className="auth-subtitle">这项选择会决定故事中谁代表你。请按真实情况选择，确认后将永久保存，之后不能更改。</p>
      <div className="identity-options">
        <button type="button" className={"identity-option" + (identityGender === "male" ? " selected" : "")} onClick={() => setIdentityGender("male")}><img src="/assets/leon-avatar.jpg" alt="Leon" /><strong>男性</strong><span>Leon 是故事主角，Emma 是你的同学与练习伙伴。</span></button>
        <button type="button" className={"identity-option" + (identityGender === "female" ? " selected" : "")} onClick={() => setIdentityGender("female")}><img src="/assets/emma-avatar.jpg" alt="Emma" /><strong>女性</strong><span>Emma 是故事主角，Leon 是你的同学与练习伙伴。</span></button>
      </div>
      <button className="primary-button" disabled={!identityGender} onClick={() => setIdentityConfirmStep(true)}>继续确认</button>
    </> : <>
      <p className="auth-subtitle">请再次核对：你选择的是<strong>{identityGender === "male" ? "男性 · Leon 作为故事主角" : "女性 · Emma 作为故事主角"}</strong>。这会永久决定故事视角，管理员也不能替你修改。</p>
      <div className="identity-confirm"><img src={identityGender === "male" ? "/assets/leon-avatar.jpg" : "/assets/emma-avatar.jpg"} alt="故事主角" /><span>故事主角</span><strong>{identityGender === "male" ? "Leon" : "Emma"}</strong><small>{identityGender === "male" ? "同学 Emma 将与你一起学习" : "同学 Leon 将与你一起学习"}</small></div>
      <button className="primary-button" disabled={identitySaving} onClick={confirmStoryIdentity}>{identitySaving ? "正在保存…" : "确认选择并开始旅程"}</button>
      <button className="text-button identity-back" onClick={() => setIdentityConfirmStep(false)}>返回重新选择</button>
    </>}
    {identityError && <p className="auth-error" role="alert">{identityError}</p>}
    <p className="muted-note">开屏动画素材尚未接入；身份保存后会先进入应用，不播放占位动画。后续接入正式动画时，将按已保存的主角版本播放。</p>
  </section></main>;

  return <div className="journey-app">
    <header className="topbar">
      <div className="brand-mark">EJ</div><div className="brand-copy"><strong>English Journey</strong><span>让英语成为旅程</span></div><div className="top-spacer" />
      <button className="avatar-button" aria-label="个人资料" onClick={() => setTab("me")}><img src={identity?.protagonist === "emma" ? "/assets/emma-avatar.jpg" : "/assets/leon-avatar.jpg"} alt={identity?.protagonist === "emma" ? "Emma" : "Leon"} /></button>
    </header>

    {tab === "home" && <main className="page home-page">
      <section className="welcome-block"><p className="eyebrow">YOUR ENGLISH JOURNEY</p><h1>今天，想从哪里开始？</h1><p>一点点开口，一步步走向自然表达。</p></section>
      <button className="text-button" style={{marginBottom:14}} onClick={() => setTab("diagnostic")}>开始 / 重做英语水平诊断 →</button>
      {!hasDiagnostic && <section className="daily-card"><div className="daily-copy"><span className="pill">开始之前</span><h2>先了解你的英语起点</h2><p>完成一次简短诊断，Emma 才能更准确地安排适合你的学习路线。</p><div className="meta-row"><span>约 8 分钟</span><span>·</span><span>词汇 · 语法 · 阅读</span></div><button className="primary-button" onClick={() => setTab("diagnostic")}>开始水平诊断 <span>→</span></button></div><div className="scene-art"><div className="sun-glow" /><div className="campus-line line-one" /><div className="campus-line line-two" /><div className="table-shape" /><span className="scene-caption">YOUR STARTING POINT</span></div></section>}
      <section className="daily-card" hidden={!hasDiagnostic}>
        <div className="daily-copy"><span className="pill">今日情境</span><h2>{scenario?.title ?? "正在准备今日情境"}</h2><p>{scenario?.summary ?? (lessonError || "Emma 正在为你准备今天的练习。")}</p><div className="meta-row"><span>约 {scenario?.estimated_minutes ?? 10} 分钟</span><span>·</span><span>{scenario?.skills?.map(skill => ({ speaking: "口语", listening: "听力", vocabulary: "词汇", grammar: "语法", reading: "阅读", writing: "写作", pronunciation: "发音" }[skill] || skill)).join(" · ")}</span></div><button className="primary-button" onClick={startLesson} disabled={!scenario}>开始这段情境 <span>→</span></button></div>
        <div className="scene-art" aria-label="剑桥咖啡馆情境"><div className="sun-glow" /><div className="campus-line line-one" /><div className="campus-line line-two" /><div className="table-shape" /><span className="scene-caption">CAMBRIDGE · CAFÉ</span></div>
      </section>
      <section className="home-lower"><div className="section-heading"><div><p className="eyebrow">YOUR PROGRESS</p><h2>学习进展</h2></div><button className="text-button" onClick={() => setTab("growth")}>查看成长 →</button></div>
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
      <div className="lesson-heading"><button className="back-button" onClick={() => setTab("home")} aria-label="返回首页">‹</button><div><span className="eyebrow">情境学习 · CAMBRIDGE</span><strong>{scenario?.title ?? "今日情境"}</strong></div><span className="task-count">{task ? taskIndex + 1 : 0} / {tasks.length}</span></div>
      <div className="lesson-progress"><i style={{ width: (tasks.length ? ((taskIndex + (submission ? 1 : 0)) / tasks.length * 100) : 0) + "%" }} /></div>
      <section className="dialogue-scene"><div className="scene-topline"><span>CAMBRIDGE · {scenario?.title ?? "情境对话"}</span><span>第 {taskIndex + 1} 段对话</span></div>
        {currentDialogue.map((line, index) => {
          const character = characterProfiles[line.speaker];
          const isLearner = line.speaker === identity?.protagonist;
          return isLearner ? (
            <div className="dialogue-row leon-row" key={index}><div className="bubble-wrap"><span className="speaker">{character.name.toUpperCase()}</span><div className="speech-bubble learner-bubble"><p>{renderWordText(line.text, line.translation_zh)}</p><small hidden={!showChineseHelp}>{line.translation_zh}</small><button className="text-button" onClick={() => speakEnglish(line.text, line.speaker)}>▶ 听 {character.name} 说</button></div></div><img src={character.avatar} alt={character.name} /></div>
          ) : (
            <div className="dialogue-row emma-row" key={index}><img src={character.avatar} alt={character.name} /><div className="bubble-wrap"><span className="speaker">{character.name.toUpperCase()}</span><div className="speech-bubble"><p>{renderWordText(line.text, line.translation_zh)}</p><small hidden={!showChineseHelp}>{line.translation_zh}</small><button className="text-button" onClick={() => speakEnglish(line.text, line.speaker)}>▶ 听 {character.name} 说</button></div></div></div>
          );
        })}
      </section>
      <section className="task-card">
        {task ? <><div className="task-top"><span className="task-kind">{task.kind === "single_choice" ? "互动选择" : task.kind}</span><div className="task-tools"><button className="hint-button" onClick={() => setShowHint(value => !value)}>{showHint ? "收起提示" : "给我一点提示"}</button><button className="hint-button" onClick={() => setShowChineseHelp(value => !value)}>{showChineseHelp ? "隐藏中文辅助" : "需要中文辅助？"}</button></div></div>
          <h2>{renderWordText(task.prompt, task.instruction_zh)}</h2>{showChineseHelp && <p className="task-chinese chinese-help">{task.instruction_zh}</p>}{task.skill === "listening" && <button className="text-button" onClick={() => speakEnglish((task as Task & {audio_text?:string}).audio_text || task.prompt)}>▶ 听一听</button>}
          {showHint && <div className="hint-panel">先读懂情境，再选择你在真实交流中会说的表达。</div>}
          {task.kind === "short_text" ? <label className="writing-answer"><span>你的英文表达</span><textarea value={selected} onChange={event => setSelected(event.target.value)} placeholder="在这里输入你的英文句子…" rows={3} disabled={Boolean(submission) || submitting} /></label> : <div className="answer-list">{(task.options ?? []).map((option, index) => <button key={option.id} className={"answer-option" + (selected === option.id ? " selected" : "") + (submission && option.id === submission.correct_option_id ? " answer-correct" : "") + (submission && selected === option.id && !isCorrect ? " answer-wrong" : "")} onClick={() => !submission && setSelected(option.id)} disabled={Boolean(submission) || submitting}><span className="option-letter">{String.fromCharCode(65 + index)}</span><span>{option.text}</span>{submission && option.id === submission.correct_option_id && <span className="answer-mark">✓</span>}</button>)}</div>}
          {selected && !submission && <p className="selection-note" role="status">已选择一个答案。点击「确认答案」，Emma 会告诉你结果。</p>}{submission && <div className={"feedback " + (isCorrect ? "feedback-good" : "feedback-retry")} role="status"><strong>{isCorrect ? "回答正确，做得好！" : "这次没有选对，看看正确表达，再试着记住它。"}</strong><p>{submission.feedback_zh}</p></div>}
          <button className="primary-button task-submit" onClick={submission ? next : submit} disabled={!selected || submitting}>{submitting ? "正在提交…" : submission ? taskIndex === tasks.length - 1 ? "完成本次情境" : "继续下一步" : "确认答案"}</button>
        </> : <p className="task-chinese">{lessonError || "正在加载学习内容…"}</p>}
        {lessonError && <p className="auth-error" role="alert">{lessonError}</p>}
      </section>
      {lookup && <div className="lookup-backdrop" onClick={() => setLookup(null)}><section className="lookup-card" onClick={event => event.stopPropagation()}><button className="lookup-close" onClick={() => setLookup(null)}>×</button><span className="eyebrow">单词卡片</span><h2>{lookup.word}</h2><p className="phonetic">{lookup.phonetic}</p><p>{lookup.meaning}</p>{lookup.lookup_count > 0 && <p className="lookup-note">已查询 {lookup.lookup_count} 次 · 已加入待复习词汇</p>}<span className="lookup-note">点击关闭，继续情境</span></section></div>}
    </main>}

    {tab === "growth" && <main className="page simple-page"><p className="eyebrow">YOUR GROWTH</p><h1>每一次练习，都是进步。</h1>
      {studyPlan && <section className="task-card"><span className="pill">你的动态学习路线</span><h2>初始综合参考 {studyPlan.estimated_level}</h2><p className="task-chinese">七项能力分别评估，强项不会掩盖薄弱项。选择一项能力，开始有针对性的强化。</p><div className="answer-list">{studyPlan.daily_blocks.map((block,index)=><div className="setting-card" key={index}><div><strong>{block.focus}</strong><span>{block.skills.map(skill=>(skillLabels[skill] || skill)).join(" · ")}</span></div><strong>{block.minutes} 分钟</strong></div>)}</div><p className="muted-note">{studyPlan.note_zh}</p></section>}
      <section className="task-card skill-practice-section"><div className="task-top"><span className="pill">七项能力 · 独立成长</span><span className="task-count">专项强化</span></div><h2>今天想加强哪一项？</h2><p className="task-chinese">系统会根据每项能力自己的练习证据调整难度。证据不足时先从基础开始。</p>
        <div className="skill-grid">{["vocabulary","grammar","listening","speaking","reading","writing","pronunciation"].map(skill => { const item = skillProgress.find(entry => entry.skill === skill); return <button key={skill} className={"skill-tile" + (focusedSkill === skill ? " selected" : "")} onClick={() => loadFocusedPractice(skill)}><strong>{skillLabels[skill]}</strong><span>{item?.estimated_level ?? "待评估"}</span><small>{item?.status_zh ?? "等待练习证据"}</small></button>; })}</div>
        {focusedLoading && <p className="task-chinese">Emma 正在准备这项专项练习…</p>}
        {focusedError && <p className="auth-error" role="alert">{focusedError}</p>}
        {focusedPractice && <div className="focused-practice"><div className="task-top"><span className="task-kind">{focusedPractice.skill_zh}专项</span><span className="task-count">{focusedPractice.level}</span></div><h3>{focusedPractice.item.prompt}</h3>{focusedPractice.mastery.measurement_note_zh && <p className="muted-note">{focusedPractice.mastery.measurement_note_zh}</p>}
          {focusedPractice.item.audio_text && <button className="text-button" onClick={() => speakEnglish(focusedPractice.item.audio_text!)}>▶ 听一听</button>}
          {focusedPractice.item.kind === "write_text" ? <textarea className="focused-textarea" value={focusedAnswer} onChange={event => setFocusedAnswer(event.target.value)} placeholder="用英文写下你的表达…" disabled={Boolean(focusedResult)} /> : focusedPractice.item.kind === "repeat" ? <button className={"answer-option" + (focusedAnswer ? " selected" : "")} onClick={() => { speakEnglish(focusedPractice.item.audio_text || ""); setFocusedAnswer("completed"); }} disabled={Boolean(focusedResult)}>▶ 我已经跟读完成</button> : <div className="answer-list">{(focusedPractice.item.options ?? []).map(option => <button key={option} aria-pressed={focusedAnswer === option} className={"answer-option" + (focusedAnswer === option ? " selected" : "")} onClick={() => !focusedResult && setFocusedAnswer(option)} disabled={Boolean(focusedResult)}>{option}</button>)}</div>}{focusedAnswer && !focusedResult && <p className="selection-note" role="status">已记录你的选择。提交后，Emma 会给出结果和解释。</p>}
          {focusedResult && <div className={"feedback " + (focusedResult.correct ? "feedback-good" : "feedback-retry")} role="status"><strong>{focusedResult.correct ? "这一步完成得不错！" : "这次没有选对，别着急。"}</strong><p>{focusedResult.feedback_zh}</p>{!focusedResult.correct && focusedResult.correct_answer && <p className="answer-reveal"><strong>参考表达：</strong>{focusedResult.correct_answer}</p>}<p>{focusedResult.next_step_zh}</p></div>}
          <button className="primary-button task-submit" onClick={focusedResult ? (focusedResult.correct ? returnToStoryAfterPractice : () => { setFocusedResult(null); setFocusedAnswer(""); }) : submitFocusedPractice} disabled={focusedLoading || (!focusedResult && !focusedAnswer)}>{focusedLoading ? "正在提交…" : focusedResult ? (focusedResult.correct ? "进入新故事情境" : "再试一次") : "提交专项练习"}</button>
        </div>}
      </section>
      <section className="progress-card"><div className="progress-ring" style={{ "--progress": progress + "%" } as CSSProperties}><span>{progress}%</span></div><div><strong>故事情境学习记录</strong><p>已完成 {completedCount} 个互动任务 · 正确 {overview?.correct_tasks ?? 0} 次</p><div className="progress-track"><i style={{ width: progress + "%" }} /></div></div></section>
      {(reviewWords.length > 0 || reviewMessage) && <section className="task-card vocabulary-review-section"><span className="pill">间隔复习</span>{reviewWords.length > 0 && <><h2>{reviewWords.filter(item => item.due).length} 个今天可复习 · {reviewWords.length} 个待巩固</h2><p className="task-chinese">先看英文，想一想中文意思，再诚实选择是否记住。答对后复习间隔会逐步延长。</p><div className="answer-list">{reviewWords.slice(0,12).map(item => <div className="review-word-card" key={item.word}><div className="review-word-heading"><div><strong>{item.word}</strong><small>{item.phonetic} · 查询 {item.lookup_count} 次 · 已复习 {item.review_attempts} 次</small></div><span>{item.due ? "现在复习" : "稍后复习"}</span></div><p>{item.meaning}</p>{item.contexts.length > 0 && <small className="review-context">原句：{item.contexts[0]}</small>}{item.due ? <div className="review-actions"><button className="review-known" onClick={() => submitVocabularyReview(item.word, true)} disabled={Boolean(reviewBusyWord)}>{reviewBusyWord === item.word ? "保存中…" : "记住了"}</button><button className="review-unknown" onClick={() => submitVocabularyReview(item.word, false)} disabled={Boolean(reviewBusyWord)}>还不熟</button></div> : <small className="review-next">下次复习：{item.next_review_at ? new Date(item.next_review_at).toLocaleDateString("zh-CN") : "待安排"}</small>}</div>)}</div></>}{reviewMessage && <p className="selection-note" role="status">{reviewMessage}</p>}</section>}
      <p className="muted-note">专项练习不是孤立刷题：完成后回到新的故事情境，系统再观察你能否自然运用。</p><button className="primary-button" onClick={startLesson} disabled={!scenario}>继续故事情境</button></main>}

    {tab === "me" && <main className="page simple-page"><p className="eyebrow">YOUR SPACE</p><h1>我的旅程</h1><div className="profile-card"><img src={identity?.protagonist === "emma" ? "/assets/emma-avatar.jpg" : "/assets/leon-avatar.jpg"} alt={identity?.protagonist === "emma" ? "Emma" : "Leon"} /><div><strong>{user.username}</strong><span>{user.role === "super_admin" ? "最高管理员" : user.role === "admin" ? "管理员" : "English Journey 学习者"}</span><small>故事主角：{identity?.protagonist === "emma" ? "Emma" : "Leon"} · 已永久确认</small></div></div><section className="setting-card"><div><strong>每日学习目标</strong><span>按自己的节奏，稳步前进</span></div><select value={goalMinutes} onChange={event => saveDailyGoal(Number(event.target.value))}><option value={30}>30 分钟</option><option value={45}>45 分钟</option><option value={60}>60 分钟</option><option value={90}>90 分钟</option></select></section><p className="muted-note">当前每日目标：{goalMinutes} 分钟。</p><button className="logout-button" onClick={handleLogout}>退出登录</button></main>}

    <nav className="bottom-nav" aria-label="主导航"><button className={tab === "home" ? "active" : ""} onClick={() => setTab("home")}><span>⌂</span><small>首页</small></button><button className={tab === "learn" ? "active" : ""} onClick={() => setTab("learn")}><span>✧</span><small>学习</small></button><button className={tab === "growth" ? "active" : ""} onClick={() => setTab("growth")}><span>◷</span><small>成长</small></button><button className={tab === "me" ? "active" : ""} onClick={() => setTab("me")}><span>◎</span><small>我的</small></button></nav>
  </div>;
}
