import { FormEvent, useEffect, useState } from "react";

type User = { id: number; username: string; role: string; is_active: boolean };
const roleNames: Record<string, string> = { super_admin: "最高管理员", admin: "管理员", learner: "学习者" };

export default function App() {
  const [token, setToken] = useState(localStorage.getItem("ej_token") || "");
  const [user, setUser] = useState<User | null>(null);
  const [users, setUsers] = useState<User[]>([]);
  const [username, setUsername] = useState("Leon");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function api(path: string, init: RequestInit = {}) {
    const response = await fetch(path, { ...init, headers: { "Content-Type": "application/json", ...(token ? { Authorization: "Bearer " + token } : {}), ...init.headers } });
    const body = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(body.detail || "请求失败");
    return body;
  }

  useEffect(() => {
    if (!token) { setUser(null); return; }
    api("/api/auth/me").then(setUser).catch(() => { localStorage.removeItem("ej_token"); setToken(""); setUser(null); });
  }, [token]);

  useEffect(() => {
    if (user?.role === "super_admin") api("/api/admin/users").then(setUsers).catch(() => setError("无法读取用户列表"));
  }, [user]);

  async function login(event: FormEvent) {
    event.preventDefault(); setLoading(true); setError("");
    try {
      const response = await fetch("/api/auth/login", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ username, password }) });
      const body = await response.json();
      if (!response.ok) throw new Error(body.detail || "登录失败");
      localStorage.setItem("ej_token", body.access_token); setToken(body.access_token); setUser(body.user); setPassword("");
    } catch (e) { setError(e instanceof Error ? e.message : "登录失败"); }
    finally { setLoading(false); }
  }

  async function logout() {
    try { await api("/api/auth/logout", { method: "POST" }); } catch { /* local logout still clears the credential */ }
    localStorage.removeItem("ej_token"); setToken(""); setUser(null); setUsers([]);
  }

  if (!user) return <main className="login-wrap"><section className="login-card">
    <div className="logo">EJ</div><p className="kicker">A NEW CHAPTER BEGINS</p><h1>English Journey</h1><p className="sub">让英语学习，成为一段真实的旅程。</p>
    <form onSubmit={login}><label>用户名<input value={username} onChange={e => setUsername(e.target.value)} autoComplete="username" required/></label><label>密码<input type="password" value={password} onChange={e => setPassword(e.target.value)} autoComplete="current-password" required/></label><button disabled={loading}>{loading ? "正在登录…" : "登录"}</button></form>
    {error && <p className="error">{error}</p>}
  </section></main>;

  return <main className="app-shell"><header><div className="logo compact">EJ</div><div><strong>English Journey</strong><small>英语学习旅程</small></div><span className="grow"/><span className="role">{roleNames[user.role] || user.role}</span><button className="ghost" onClick={logout}>退出</button></header>
    <section className="hero"><p className="kicker">WELCOME BACK</p><h1>你好，{user.username}</h1><p>新的旅程，从这里开始。</p></section>
    {user.role === "super_admin" && <section className="panel"><h2>用户管理</h2><p className="sub">最高管理员账号已登录。这里是新用户系统的第一阶段。</p>{users.map(item => <div className="user" key={item.id}><strong>{item.username}</strong><span>{roleNames[item.role] || item.role}</span><span>{item.is_active ? "正常" : "已停用"}</span></div>)}</section>}
  </main>;
}
