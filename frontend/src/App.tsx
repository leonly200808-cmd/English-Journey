import { useEffect, useMemo, useState, type CSSProperties, type FormEvent } from "react";

type Tab = "home" | "learn" | "growth" | "me";
type User = { id: number; username: string; role: string; is_active: boolean };
type Task = { id: string; kind: string; prompt: string; chinese: string; options: string[]; answer: string; explanation: string };
const tasks: Task[] = [
  { id: "cafe-01-choice", kind: "听懂情境", prompt: "Would you like to sit by the window?", chinese: "Emma 在咖啡馆问你：你想坐在窗边吗？", options: ["Yes, that would be lovely.", "I am window.", "Yesterday I sit."], answer: "Yes, that would be lovely.", explanation: "用 “Yes, that would be lovely.” 礼貌地接受邀请，意思是“好呀，那太好了”。" },
  { id: "cafe-02-order", kind: "组织表达", prompt: "把单词排成自然的句子", chinese: "表达：我想要一杯热咖啡。", options: ["I'd like a hot coffee, please.", "I like hot please coffee.", "A coffee hot I would."], answer: "I'd like a hot coffee, please.", explanation: "点单时可以说 “I'd like …, please.”，比直接说 “I want” 更自然、礼貌。" },
  { id: "cafe-03-fill", kind: "补全对话", prompt: "Could I have a _____ of water?", chinese: "选择合适的量词，完成 Leon 的点单。", options: ["glass", "window", "table"], answer: "glass", explanation: "“a glass of water” 是“一杯水”。glass 在这里表示玻璃杯，也可作量词。" }
];
const words = [
  { word: "would", phonetic: "/wʊd/", meaning: "会；愿意（用于礼貌表达）" },
  { word: "lovely", phonetic: "/ˈlʌvli/", meaning: "很棒的；令人愉快的" },
  { word: "window", phonetic: "/ˈwɪndoʊ/", meaning: "窗户" },
  { word: "please", phonetic: "/pliːz/", meaning: "请（用于礼貌表达）" }
];

export default function App() {
  const [token, setToken] = useState(() => localStorage.getItem("ej_token") || "");
  const [user, setUser] = useState<User | null>(null);
  const [loginName, setLoginName] = useState("Leon");
  const [loginPassword, setLoginPassword] = useState("");
  const [authError, setAuthError] = useState("");
  const [authLoading, setAuthLoading] = useState(false);
  const [checkingSession, setCheckingSession] = useState(Boolean(token));
  const [tab, setTab] = useState<Tab>("home");
  const [taskIndex, setTaskIndex] = useState(0);
  const [selected, setSelected] = useState("");
  const [submitted, setSubmitted] = useState(false);
  const [completed, setCompleted] = useState<string[]>([]);
  const [feedbackText, setFeedbackText] = useState("");
  const [submitError, setSubmitError] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [lookup, setLookup] = useState<(typeof words)[number] | null>(null);
  const [showHint, setShowHint] = useState(false);
  const [goalMinutes, setGoalMinutes] = useState(60);
  useEffect(() => {
    if (!token) { setUser(null); setCheckingSession(false); return; }
    let active = true;
    setCheckingSession(true);
    fetch("/api/auth/me", { headers: { Authorization: "Bearer " + token } })
      .then(async response => {
        const body = await response.json().catch(() => ({}));
        if (!response.ok) throw new Error(body.detail || "登录状态已失效");
        return body as User;
      })
      .then(account => { if (active) setUser(account); })
      .catch(() => {
        if (active) { localStorage.removeItem("ej_token"); setToken(""); setUser(null); }
      })
      .finally(() => { if (active) setCheckingSession(false); });
    return () => { active = false; };
  }, [token]);

  useEffect(() => {
    if (!user || !token) return;
    let active = true;
    fetch("/api/learning/overview", { headers: { Authorization: "Bearer " + token } })
      .then(response => response.ok ? response.json() : Promise.reject(new Error("学习进度暂不可用")))
      .then(data => {
        if (active && Array.isArray(data.evidence)) {
          setCompleted(data.evidence.filter((item: { correct: boolean; task_id: string }) => item.correct).map((item: { task_id: string }) => item.task_id));
        }
      })
      .catch(() => { /* keep this session's local progress visible if history is unavailable */ });
    return () => { active = false; };
  }, [user, token]);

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
    try { await fetch("/api/auth/logout", { method: "POST", headers: { Authorization: "Bearer " + token } }); } catch { /* local token is still cleared */ }
    localStorage.removeItem("ej_token"); setToken(""); setUser(null); setTab("home");
  }

  if (checkingSession) return <main className="auth-screen"><section className="auth-card"><div className="brand-mark">EJ</div><h1>English Journey</h1><p>正在恢复登录状态…</p></section></main>;
  if (!user) return <main className="auth-screen"><section className="auth-card">
    <div className="brand-mark">EJ</div><p className="eyebrow">A NEW CHAPTER BEGINS</p><h1>English Journey</h1><p className="auth-subtitle">让英语学习，成为一段真实的旅程。</p>
    <form onSubmit={handleLogin}><label>用户名<input value={loginName} onChange={event => setLoginName(event.target.value)} autoComplete="username" autoCapitalize="none" required /></label><label>密码<input type="password" value={loginPassword} onChange={event => setLoginPassword(event.target.value)} autoComplete="current-password" required /></label><button className="primary-button" disabled={authLoading}>{authLoading ? "正在登录…" : "登录 English Journey"}</button></form>
    {authError && <p className="auth-error" role="alert">{authError}</p>}
  </section></main>;

  const task = tasks[taskIndex];
  const progress = useMemo(() => Math.round((completed.length / tasks.length) * 100), [completed.length]);
  const isCorrect = submitted && selected === task.answer;

  function choose(value: string) {
    if (!submitted) setSelected(value);
  }
  async function submit() {
    if (!selected || submitted || submitting) return;
    setSubmitting(true);
    setSubmitError("");
    try {
      const optionIndex = task.options.indexOf(selected);
      const answer = String.fromCharCode(97 + optionIndex);
      const response = await fetch("/api/learning/scenarios/cambridge-cafe-01/tasks/" + task.id + "/submit", {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: "Bearer " + token },
        body: JSON.stringify({ answer })
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "提交失败，请稍后重试");
      setSubmitted(true);
      setFeedbackText(body.feedback_zh || task.explanation);
      if (body.correct) setCompleted(current => current.includes(task.id) ? current : [...current, task.id]);
    } catch (error) {
      setSubmitError(error instanceof Error ? error.message : "提交失败，请稍后重试");
    } finally { setSubmitting(false); }
  }
  function next() {
    if (taskIndex < tasks.length - 1) {
      setTaskIndex(current => current + 1);
      setSelected("");
      setSubmitted(false);
      setShowHint(false);
      setFeedbackText("");
      setSubmitError("");
    } else {
      setTab("growth");
      setTaskIndex(0);
      setSelected("");
      setSubmitted(false);
    }
  }
  function startLesson() {
    setTab("learn");
    setTaskIndex(0);
    setSelected("");
    setSubmitted(false);
    setShowHint(false);
  }

  return <div className="journey-app">
    <header className="topbar">
      <div className="brand-mark">EJ</div>
      <div className="brand-copy"><strong>English Journey</strong><span>让英语成为旅程</span></div>
      <div className="top-spacer" />
      <button className="avatar-button" aria-label="个人资料" onClick={() => setTab("me")}><img src="/assets/leon-avatar.jpg" alt="Leon" /></button>
    </header>

    {tab === "home" && <main className="page home-page">
      <section className="welcome-block"><p className="eyebrow">YOUR ENGLISH JOURNEY</p><h1>今天，想从哪里开始？</h1><p>一点点开口，一步步走向自然表达。</p></section>
      <section className="daily-card">
        <div className="daily-copy"><span className="pill">今日情境</span><h2>在剑桥咖啡馆</h2><p>和 Emma 一起点一杯咖啡，练习真实生活中的礼貌表达。</p><div className="meta-row"><span>约 10 分钟</span><span>·</span><span>口语 · 听力 · 词汇</span></div><button className="primary-button" onClick={startLesson}>开始这段情境 <span>→</span></button></div>
        <div className="scene-art" aria-label="剑桥咖啡馆情境"><div className="sun-glow" /><div className="campus-line line-one" /><div className="campus-line line-two" /><div className="table-shape" /><span className="scene-caption">CAMBRIDGE · CAFÉ</span></div>
      </section>
      <section className="home-lower">
        <div className="section-heading"><div><p className="eyebrow">YOUR PROGRESS</p><h2>学习进展</h2></div><button className="text-button" onClick={() => setTab("growth")}>查看成长 →</button></div>
        <div className="progress-card"><div className="progress-ring" style={{ "--progress": progress + "%" } as CSSProperties}><span>{progress}%</span></div><div><strong>今天的情境练习</strong><p>完成 {completed.length} / {tasks.length} 个互动任务</p><div className="progress-track"><i style={{ width: progress + "%" }} /></div></div></div>
        <div className="encouragement"><img src="/assets/emma-avatar.jpg" alt="Emma" /><p><strong>Emma</strong><span>准备好了吗？我们一起去咖啡馆吧。</span></p><span className="sparkle">✦</span></div>
      </section>
    </main>}

    {tab === "learn" && <main className="page lesson-page">
      <div className="lesson-heading"><button className="back-button" onClick={() => setTab("home")} aria-label="返回首页">‹</button><div><span className="eyebrow">情境学习 · CAMBRIDGE CAFÉ</span><strong>在咖啡馆点单</strong></div><span className="task-count">{taskIndex + 1} / {tasks.length}</span></div>
      <div className="lesson-progress"><i style={{ width: ((taskIndex + (submitted ? 1 : 0)) / tasks.length * 100) + "%" }} /></div>
      <section className="dialogue-scene">
        <div className="scene-topline"><span>CAMBRIDGE COLLEGE CAFÉ</span><span>下午 · 阳光明媚</span></div>
        <div className="dialogue-row emma-row"><img src="/assets/emma-avatar.jpg" alt="Emma" /><div className="bubble-wrap"><span className="speaker">EMMA</span><div className="speech-bubble"><p>Would you like to sit by the <button className="word-inline" onClick={() => setLookup(words[2])}>window</button>?</p><small>你想坐在窗边吗？</small></div></div></div>
        <div className="dialogue-row leon-row"><div className="bubble-wrap"><span className="speaker">LEON</span><div className="speech-bubble learner-bubble"><p>That sounds lovely!</p><small>听起来真不错！</small></div></div><img src="/assets/leon-avatar.jpg" alt="Leon" /></div>
      </section>
      <section className="task-card">
        <div className="task-top"><span className="task-kind">{task.kind}</span><button className="hint-button" onClick={() => setShowHint(value => !value)}>{showHint ? "收起提示" : "给我一点提示"}</button></div>
        <h2>{task.prompt}</h2><p className="task-chinese">{task.chinese}</p>
        {showHint && <div className="hint-panel">先想一想：在真实对话中，哪一种说法最自然、最礼貌？</div>}
        <div className="answer-list">{task.options.map((option, index) => <button key={option} className={"answer-option" + (selected === option ? " selected" : "") + (submitted && option === task.answer ? " answer-correct" : "") + (submitted && selected === option && !isCorrect ? " answer-wrong" : "")} onClick={() => choose(option)} disabled={submitted}><span className="option-letter">{String.fromCharCode(65 + index)}</span><span>{option}</span>{submitted && option === task.answer && <span className="answer-mark">✓</span>}</button>)}</div>
        {submitted && <div className={"feedback " + (isCorrect ? "feedback-good" : "feedback-retry")}><strong>{isCorrect ? "回答正确，做得好！" : "这次还差一点，我们记住正确表达。"}</strong><p>{feedbackText || task.explanation}</p></div>}
        {submitError && <p className="auth-error" role="alert">{submitError}</p>}<button className="primary-button task-submit" onClick={submitted ? next : submit} disabled={!selected || submitting}>{submitted ? taskIndex === tasks.length - 1 ? "完成本次情境" : "继续下一步" : submitting ? "正在提交…" : "确认答案"}</button>
      </section>
      {lookup && <div className="lookup-backdrop" onClick={() => setLookup(null)}><section className="lookup-card" onClick={event => event.stopPropagation()}><button className="lookup-close" onClick={() => setLookup(null)}>×</button><span className="eyebrow">单词卡片</span><h2>{lookup.word}</h2><p className="phonetic">{lookup.phonetic}</p><p>{lookup.meaning}</p><span className="lookup-note">点击关闭，继续情境</span></section></div>}
    </main>}

    {tab === "growth" && <main className="page simple-page"><p className="eyebrow">YOUR GROWTH</p><h1>每一次练习，都是进步。</h1><section className="progress-card"><div className="progress-ring" style={{ "--progress": progress + "%" } as CSSProperties}><span>{progress}%</span></div><div><strong>咖啡馆情境</strong><p>已完成 {completed.length} / {tasks.length} 个任务</p><div className="progress-track"><i style={{ width: progress + "%" }} /></div></div></section><p className="muted-note">当前显示本次体验的练习结果。完整学习历史与跨设备同步将在后续功能阶段接入。</p><button className="primary-button" onClick={startLesson}>继续练习</button></main>}

    {tab === "me" && <main className="page simple-page"><p className="eyebrow">YOUR SPACE</p><h1>我的旅程</h1><div className="profile-card"><img src="/assets/leon-avatar.jpg" alt="Leon" /><div><strong>{user.username}</strong><span>{user.role === "super_admin" ? "最高管理员" : user.role === "admin" ? "管理员" : "English Journey 学习者"}</span></div></div><section className="setting-card"><div><strong>每日学习目标</strong><span>按自己的节奏，稳步前进</span></div><select value={goalMinutes} onChange={event => setGoalMinutes(Number(event.target.value))}><option value={30}>30 分钟</option><option value={45}>45 分钟</option><option value={60}>60 分钟</option><option value={90}>90 分钟</option></select></section><p className="muted-note">故事主角身份、账号设置和开屏动画入口将在对应功能开发阶段接入。</p><button className="logout-button" onClick={handleLogout}>退出登录</button></main>}

    <nav className="bottom-nav" aria-label="主导航">
      <button className={tab === "home" ? "active" : ""} onClick={() => setTab("home")}><span>⌂</span><small>首页</small></button>
      <button className={tab === "learn" ? "active" : ""} onClick={() => setTab("learn")}><span>✧</span><small>学习</small></button>
      <button className={tab === "growth" ? "active" : ""} onClick={() => setTab("growth")}><span>◷</span><small>成长</small></button>
      <button className={tab === "me" ? "active" : ""} onClick={() => setTab("me")}><span>◎</span><small>我的</small></button>
    </nav>
  </div>;
}
