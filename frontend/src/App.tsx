import { FormEvent, useEffect, useState } from "react";

type User = { id: number; username: string; role: string; is_active: boolean };
const roleNames: Record<string, string> = { super_admin: "最高管理员", admin: "管理员", learner: "学习者" };

export default function App() {
  const [token, setToken] = useState(() => localStorage.getItem("ej_token") || "");
  const [user, setUser] = useState<User | null>(null);
  const [username, setUsername] = useState("Leon");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [checkingSession, setCheckingSession] = useState(Boolean(token));

  useEffect(() => {
    if (!token) {
      setUser(null);
      setCheckingSession(false);
      return;
    }
    let active = true;
    setCheckingSession(true);
    fetch("/api/auth/me", { headers: { Authorization: "Bearer " + token } })
      .then(async response => {
        const body = await response.json().catch(() => ({}));
        if (!response.ok) throw new Error(body.detail || "登录状态已失效");
        return body as User;
      })
      .then(account => { if (active) { setUser(account); setError(""); } })
      .catch(() => {
        if (active) {
          localStorage.removeItem("ej_token");
          setToken("");
          setUser(null);
        }
      })
      .finally(() => { if (active) setCheckingSession(false); });
    return () => { active = false; };
  }, [token]);

  async function login(event: FormEvent) {
    event.preventDefault();
    setLoading(true);
    setError("");
    try {
      const response = await fetch("/api/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username: username.trim(), password })
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "登录失败，请检查账号和密码");
      localStorage.setItem("ej_token", body.access_token);
      setUser(body.user);
      setToken(body.access_token);
      setPassword("");
    } catch (e) {
      setError(e instanceof Error ? e.message : "暂时无法连接，请稍后重试");
    } finally {
      setLoading(false);
    }
  }

  async function logout() {
    try {
      await fetch("/api/auth/logout", { method: "POST", headers: { Authorization: "Bearer " + token } });
    } finally {
      localStorage.removeItem("ej_token");
      setToken("");
      setUser(null);
      setError("");
    }
  }

  if (checkingSession) return <main className="login-wrap"><section className="login-card" aria-live="polite"><div className="logo">EJ</div><h1>English Journey</h1><p className="sub">正在安全地恢复登录状态…</p></section></main>;

  if (!user) return <main className="login-wrap"><section className="login-card">
    <div className="logo">EJ</div><p className="kicker">A NEW CHAPTER BEGINS</p><h1>English Journey</h1><p className="sub">让英语学习，成为一段真实的旅程。</p>
    <form onSubmit={login}><label>用户名<input value={username} onChange={e => setUsername(e.target.value)} autoComplete="username" autoCapitalize="none" required/></label><label>密码<input type="password" value={password} onChange={e => setPassword(e.target.value)} autoComplete="current-password" required/></label><button disabled={loading}>{loading ? "正在登录…" : "登录"}</button></form>
    {error && <p className="error" role="alert">{error}</p>}
  </section></main>;

  return <main className="app-shell"><header><div className="logo compact">EJ</div><div><strong>English Journey</strong><small>英语学习旅程</small></div><span className="grow"/><span className="role">{roleNames[user.role] || user.role}</span><button className="ghost" onClick={logout}>退出</button></header>
    <section className="hero"><p className="kicker">WELCOME BACK</p><h1>你好，{user.username}</h1><p>新的旅程，从这里开始。</p></section>
  </main>;
}
