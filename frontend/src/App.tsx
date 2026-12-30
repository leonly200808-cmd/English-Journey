import { useEffect, useState } from "react";
import type { FormEvent } from "react";

type Account = {
  username: string;
  is_admin: boolean;
  role: "super_admin" | "admin" | "learner";
  must_change_password: boolean;
};

type LearnerProfile = {
  username: string;
  display_name: string;
  gender: "male" | "female" | null;
  experience_character: "male" | "female" | null;
  protagonist: "Leon" | "Emma" | null;
  teacher: "Leon" | "Emma" | null;
};

type ResetResult = {
  username: string;
  temporary_password: string;
  must_change_password: boolean;
  revoked_sessions: number;
};

const destinations = ["首页", "学习", "成长", "我的"];

export default function App() {
  const [account, setAccount] = useState<Account | null>(null);
  const [profile, setProfile] = useState<LearnerProfile | null>(null);
  const [profileLoading, setProfileLoading] = useState(false);
  const [activeTab, setActiveTab] = useState("首页");
  const [loading, setLoading] = useState(true);
  const [authMode, setAuthMode] = useState<"login" | "register">("login");
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [targetUsername, setTargetUsername] = useState("");
  const [managedAccounts, setManagedAccounts] = useState<Array<{ username: string; role: string }>>([]);
  const [createUsername, setCreateUsername] = useState("");
  const [createPassword, setCreatePassword] = useState("");
  const [createRole, setCreateRole] = useState<"learner" | "admin">("learner");
  const [newPassword, setNewPassword] = useState("");
  const [profileName, setProfileName] = useState("");
  const [temporaryPassword, setTemporaryPassword] = useState("");
  const [notice, setNotice] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function loadAccount() {
    try {
      const response = await fetch("/api/auth/me", { credentials: "include" });
      if (response.ok) { setProfileLoading(true); setAccount((await response.json()) as Account); }
      else setAccount(null);
    } catch {
      setAccount(null);
    } finally {
      setLoading(false);
    }
  }

  async function loadProfile() {
    setProfileLoading(true);
    try {
      const response = await fetch("/api/profile/me", { credentials: "include" });
      if (!response.ok) throw new Error("无法读取个人资料。");
      const data = (await response.json()) as LearnerProfile;
      setProfile(data);
      setProfileName(data.display_name);
    } catch {
      setProfile(null);
      setError("个人资料暂时无法读取，请刷新页面重试。");
    } finally {
      setProfileLoading(false);
    }
  }

  useEffect(() => {
    void loadAccount();
  }, []);

  useEffect(() => {
    if (account) void loadProfile();
    else {
      setProfile(null);
      setProfileLoading(false);
    }
  }, [account?.username]);

  async function handleAuth(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      const isRegistering = authMode === "register";
      const response = await fetch(isRegistering ? "/api/auth/register" : "/api/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        credentials: "include",
        body: JSON.stringify(isRegistering
          ? { username: username.trim(), password, email: email.trim() || null }
          : { username: username.trim(), password }),
      });
      const data = (await response.json()) as Account & { detail?: string };
      if (!response.ok) throw new Error(data.detail ?? (isRegistering ? "注册失败。" : "登录失败，请检查账号和密码。"));
      setPassword("");
      if (isRegistering) {
        setAuthMode("login");
        setNotice("账号创建成功，请使用刚才设置的账号和密码登录。");
      } else {
        setProfileLoading(true);
        setAccount(data);
        setActiveTab("首页");
        setNotice("");
      }
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "暂时无法登录，请稍后重试。");
    } finally {
      setBusy(false);
    }
  }

  async function loadManagedAccounts() {
    if (account?.role !== "super_admin") return;
    try {
      const response = await fetch("/api/admin/users", { credentials: "include" });
      if (response.ok) setManagedAccounts(await response.json());
    } catch {
      setManagedAccounts([]);
    }
  }

  useEffect(() => {
    void loadManagedAccounts();
  }, [account?.role]);

  async function handleCreateAccount(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError("");
    setNotice("");
    try {
      const response = await fetch("/api/admin/users", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        credentials: "include",
        body: JSON.stringify({
          username: createUsername.trim(),
          password: createPassword,
          role: createRole,
        }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail ?? "创建账号失败。");
      setNotice(`已创建${data.role === "admin" ? "二级管理员" : "普通用户"}账号：${data.username}。首次登录必须修改密码。`);
      setCreateUsername("");
      setCreatePassword("");
      await loadManagedAccounts();
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "创建账号失败。");
    } finally {
      setBusy(false);
    }
  }

  async function handleDeleteSecondaryAdmin(usernameToDelete: string) {
    if (!window.confirm(`确定删除二级管理员“${usernameToDelete}”吗？该账号及其登录会话将被永久删除。`)) return;
    setBusy(true);
    setError("");
    setNotice("");
    try {
      const response = await fetch(`/api/admin/users/${encodeURIComponent(usernameToDelete)}`, {
        method: "DELETE",
        credentials: "include",
      });
      if (!response.ok) {
        const data = await response.json();
        throw new Error(data.detail ?? "删除失败。");
      }
      setNotice(`二级管理员“${usernameToDelete}”已删除。`);
      await loadManagedAccounts();
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "删除失败。");
    } finally {
      setBusy(false);
    }
  }

  async function handleLogout() {
    await fetch("/api/auth/logout", { method: "POST", credentials: "include" });
    setAccount(null);
    setProfile(null);
    setActiveTab("首页");
    setNotice("");
    setTemporaryPassword("");
  }

  async function handleChangePassword(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      const response = await fetch("/api/auth/change-password", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        credentials: "include",
        body: JSON.stringify({ new_password: newPassword }),
      });
      const data = (await response.json()) as Account & { detail?: string };
      if (!response.ok) throw new Error(data.detail ?? "密码修改失败。");
      setAccount(null);
      setNewPassword("");
      setNotice("密码已修改，请使用新密码重新登录。");
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "密码修改失败。");
    } finally {
      setBusy(false);
    }
  }

  async function handleResetPassword(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError("");
    setNotice("");
    setTemporaryPassword("");
    try {
      const response = await fetch("/api/admin/users/reset-password", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        credentials: "include",
        body: JSON.stringify({ username: targetUsername.trim() }),
      });
      const data = (await response.json()) as ResetResult & { detail?: string };
      if (!response.ok) throw new Error(data.detail ?? "重置密码失败。");
      setTemporaryPassword(data.temporary_password);
      setNotice(`已重置 ${data.username} 的密码，并使其 ${data.revoked_sessions} 个旧登录会话失效。`);
      setTargetUsername("");
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "重置密码失败。");
    } finally {
      setBusy(false);
    }
  }

  async function handleSelectGender(choice: "male" | "female") {
    const label = choice === "male" ? "男" : "女";
    if (!window.confirm(`你选择的是“${label}”。请确认：每个账号只能选择一次性别，确认后不能修改。是否继续？`)) return;
    setBusy(true);
    setError("");
    try {
      const response = await fetch("/api/profile/me", {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        credentials: "include",
        body: JSON.stringify({ gender: choice }),
      });
      const data = (await response.json()) as LearnerProfile & { detail?: string };
      if (!response.ok) throw new Error(data.detail ?? "保存性别失败。");
      setProfile(data);
      setProfileName(data.display_name);
      setNotice("");
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "保存性别失败。");
    } finally {
      setBusy(false);
    }
  }

  async function handleChooseCharacter(choice: "male" | "female") {
    setBusy(true);
    setError("");
    try {
      const response = await fetch("/api/profile/me", {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        credentials: "include",
        body: JSON.stringify({ experience_character: choice }),
      });
      const data = (await response.json()) as LearnerProfile & { detail?: string };
      if (!response.ok) throw new Error(data.detail ?? "保存角色偏好失败。");
      setProfile(data);
      setProfileName(data.display_name);
      setNotice("");
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "保存角色偏好失败。");
    } finally {
      setBusy(false);
    }
  }

  async function handleSaveProfile(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError("");
    setNotice("");
    try {
      const response = await fetch("/api/profile/me", {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        credentials: "include",
        body: JSON.stringify({
          display_name: profileName.trim(),
        }),
      });
      const data = (await response.json()) as LearnerProfile & { detail?: string };
      if (!response.ok) throw new Error(data.detail ?? "保存个人资料失败。");
      setProfile(data);
      setNotice("个人资料已保存。");
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "保存个人资料失败。");
    } finally {
      setBusy(false);
    }
  }

  async function copyTemporaryPassword() {
    await navigator.clipboard.writeText(temporaryPassword);
    setNotice("临时密码已复制。请通过安全方式交给好友。");
  }

  if (loading) {
    return <div className="app-shell"><main className="welcome"><p>正在检查登录状态…</p></main></div>;
  }

  if (!account) {
    return (
      <div className="app-shell">
        <header className="topbar">
          <span className="brand-mark" aria-hidden="true">EJ</span>
          <span className="brand-name">English Journey</span>
        </header>
        <main className="welcome auth-panel">
          <p className="eyebrow">{authMode === "register" ? "START YOUR JOURNEY" : "WELCOME BACK"}</p>
          <h1>{authMode === "register" ? "创建你的学习账号。" : "继续你的英语旅程。"}</h1>
          <p className="intro">{authMode === "register" ? "创建账号后即可保存自己的学习进度。" : "请使用你的 English Journey 账号登录。"}</p>
          {notice && <p className="notice" role="status">{notice}</p>}
          <form className="account-form" onSubmit={handleAuth}>
            <label>用户名<input autoComplete="username" minLength={3} maxLength={32} value={username} onChange={(event) => setUsername(event.target.value)} required /></label>
            {authMode === "register" && <label>邮箱（选填）<input type="email" autoComplete="email" value={email} onChange={(event) => setEmail(event.target.value)} /></label>}
            <label>密码<input type="password" minLength={authMode === "register" ? 10 : 1} maxLength={256} autoComplete={authMode === "register" ? "new-password" : "current-password"} value={password} onChange={(event) => setPassword(event.target.value)} required /></label>
            {authMode === "register" && <p className="form-hint">密码至少 10 位。用户名只能使用英文字母、数字、下划线或连字符。</p>}
            {error && <p className="error-message" role="alert">{error}</p>}
            <button className="primary-button" type="submit" disabled={busy}>{busy ? "请稍候…" : authMode === "register" ? "创建账号" : "登录"}</button>
          </form>
          <button className="auth-switch" type="button" onClick={() => { setAuthMode(authMode === "login" ? "register" : "login"); setError(""); setNotice(""); }}>
            {authMode === "register" ? "已有账号？返回登录" : "还没有账号？创建新账号"}
          </button>
        </main>
      </div>
    );
  }

  if (account.must_change_password) {
    return (
      <div className="app-shell">
        <header className="topbar"><span className="brand-mark">EJ</span><span className="brand-name">English Journey</span></header>
        <main className="welcome auth-panel">
          <p className="eyebrow">SECURITY FIRST</p>
          <h1>请先修改初始密码。</h1>
          <p className="intro">为了保护账号安全，继续使用前需要设置一个至少 10 位的新密码。</p>
          <form className="account-form" onSubmit={handleChangePassword}>
            <label>新密码<input type="password" minLength={10} autoComplete="new-password" value={newPassword} onChange={(event) => setNewPassword(event.target.value)} required /></label>
            {error && <p className="error-message" role="alert">{error}</p>}
            <button className="primary-button" type="submit" disabled={busy}>{busy ? "正在保存…" : "保存新密码"}</button>
          </form>
        </main>
      </div>
    );
  }

  if (profileLoading || !profile) {
    return <div className="app-shell"><main className="welcome"><p>{profileLoading ? "正在读取个人资料…" : error || "个人资料加载失败，请刷新页面。"}</p></main></div>;
  }

  if (!profile.gender) {
    return (
      <div className="app-shell">
        <header className="topbar">
          <span className="brand-mark" aria-hidden="true">EJ</span>
          <span className="brand-name">English Journey</span>
          <span className="account-chip">{account.username}</span>
        </header>
        <main className="welcome auth-panel character-onboarding">
          <p className="eyebrow">ACCOUNT SETUP</p>
          <h1>请选择你的性别。</h1>
          <p className="intro">为了完善你的个人资料，请选择真实性别。请注意：每个账号只能选择一次，确认后无法修改，也不能由本人或管理员重置。</p>
          <div className="character-choice-grid gender-choice-grid">
            <button className="character-choice-card" type="button" disabled={busy} onClick={() => void handleSelectGender("male")}>
              <span className="choice-kicker">性别选择</span>
              <strong>男</strong>
              <span className="choice-action">{busy ? "正在保存…" : "选择男"}</span>
            </button>
            <button className="character-choice-card" type="button" disabled={busy} onClick={() => void handleSelectGender("female")}>
              <span className="choice-kicker">性别选择</span>
              <strong>女</strong>
              <span className="choice-action">{busy ? "正在保存…" : "选择女"}</span>
            </button>
          </div>
          {error && <p className="error-message" role="alert">{error}</p>}
        </main>
      </div>
    );
  }

  if (!profile.experience_character) {
    return (
      <div className="app-shell">
        <header className="topbar">
          <span className="brand-mark" aria-hidden="true">EJ</span>
          <span className="brand-name">English Journey</span>
          <span className="account-chip">{account.username}</span>
        </header>
        <main className="welcome auth-panel character-onboarding">
          <p className="eyebrow">YOUR STORY BEGINS</p>
          <h1>选择你的故事主角。</h1>
          <p className="intro">这只决定故事由谁带你开启，以及谁担任你的英语老师；不代表你的真实性别。以后可以在“我的”中修改。</p>
          <div className="character-choice-grid">
            <button className="character-choice-card" type="button" disabled={busy} onClick={() => void handleChooseCharacter("male")}>
              <span className="choice-kicker">男生角色</span>
              <strong>Leon</strong>
              <span>Leon 开启故事</span>
              <span className="choice-teacher">你的英语老师：Emma</span>
              <span className="choice-action">{busy ? "正在保存…" : "选择这个故事"}</span>
            </button>
            <button className="character-choice-card" type="button" disabled={busy} onClick={() => void handleChooseCharacter("female")}>
              <span className="choice-kicker">女生角色</span>
              <strong>Emma</strong>
              <span>Emma 开启故事</span>
              <span className="choice-teacher">你的英语老师：Leon</span>
              <span className="choice-action">{busy ? "正在保存…" : "选择这个故事"}</span>
            </button>
          </div>
          <p className="form-hint">角色插画与开场动画将在沿用已确认的主视觉素材后接入；这里暂不使用替代人物图片。</p>
          {error && <p className="error-message" role="alert">{error}</p>}
        </main>
      </div>
    );
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <span className="brand-mark" aria-hidden="true">EJ</span>
        <span className="brand-name">English Journey</span>
        <span className="account-chip">{account.username}{account.role === "super_admin" ? " · 最高管理员" : account.role === "admin" ? " · 二级管理员" : ""}</span>
        <button className="text-button" onClick={() => void handleLogout()}>退出</button>
      </header>

      <main className="welcome">
        {activeTab === "我的" ? (
          <>
            <p className="eyebrow">MY ACCOUNT</p>
            <h1>我的</h1>
            <section className="foundation-card profile-card">
              <div>
                <h2>{profile.display_name || account.username}</h2>
                <p>{account.role === "super_admin" ? "Leon 最高权限管理员" : account.role === "admin" ? "二级管理员" : "学习者账号"}</p>
                <p>故事主角：{profile.protagonist} · 英语老师：{profile.teacher}</p>
              </div>
            </section>
            <section className="admin-panel">
              <h2>个人资料</h2>
              <form className="account-form" onSubmit={handleSaveProfile}>
                <label>显示名称<input value={profileName} maxLength={80} onChange={(event) => setProfileName(event.target.value)} required /></label>
                <div className="profile-readonly-field">
                  <span>真实性别</span>
                  <strong>{profile.gender === "male" ? "男" : "女"}</strong>
                  <small>每个账号仅可选择一次，确认后不可更改。</small>
                </div>
                <button className="primary-button" type="submit" disabled={busy}>保存个人资料</button>
              </form>
              <div className="admin-divider" />
              <h2>故事角色偏好</h2>
              <p className="intro">当前主角：{profile.protagonist}；英语老师：{profile.teacher}。修改后会保存，下次打开不再询问。</p>
              <div className="character-setting-actions">
                <button className={profile.experience_character === "male" ? "secondary-button selected-choice" : "secondary-button"} type="button" disabled={busy} onClick={() => void handleChooseCharacter("male")}>男生角色 · Leon 主角</button>
                <button className={profile.experience_character === "female" ? "secondary-button selected-choice" : "secondary-button"} type="button" disabled={busy} onClick={() => void handleChooseCharacter("female")}>女生角色 · Emma 主角</button>
              </div>
              {error && <p className="error-message" role="alert">{error}</p>}
              {notice && <p className="notice" role="status">{notice}</p>}
            </section>
            {account.role !== "learner" && (
              <section className="admin-panel">
                <p className="eyebrow">ADMIN TOOLS</p>
                <h2>重置普通用户密码</h2>
                <p className="intro">输入好友的用户名即可重置密码。系统会生成一次性临时密码，并让对方下次登录时必须修改。</p>
                <form className="account-form" onSubmit={handleResetPassword}>
                  <label>好友的用户名<input value={targetUsername} onChange={(event) => setTargetUsername(event.target.value)} placeholder="输入对方的账号" required /></label>
                  {error && <p className="error-message" role="alert">{error}</p>}
                  <button className="primary-button" type="submit" disabled={busy}>{busy ? "正在重置…" : "重置密码"}</button>
                </form>
                {account.role === "super_admin" && (
                  <>
                    <div className="admin-divider" />
                    <h2>创建账号</h2>
                    <p className="intro">只有 Leon 可以创建普通用户或二级管理员。新账号首次登录必须修改初始密码。</p>
                    <form className="account-form" onSubmit={handleCreateAccount}>
                      <label>新用户名<input value={createUsername} onChange={(event) => setCreateUsername(event.target.value)} minLength={3} maxLength={32} required /></label>
                      <label>初始密码<input type="password" value={createPassword} onChange={(event) => setCreatePassword(event.target.value)} minLength={10} maxLength={256} required /></label>
                      <label>账号权限<select value={createRole} onChange={(event) => setCreateRole(event.target.value as "learner" | "admin")}><option value="learner">普通用户</option><option value="admin">二级管理员</option></select></label>
                      <button className="primary-button" type="submit" disabled={busy}>{busy ? "正在创建…" : "创建账号"}</button>
                    </form>
                    <div className="admin-divider" />
                    <h2>管理二级管理员</h2>
                    {managedAccounts.length === 0 ? <p className="intro">目前还没有二级管理员。</p> : managedAccounts.map((managed) => (
                      <div className="managed-account" key={managed.username}>
                        <span>{managed.username}</span>
                        <button className="secondary-button" type="button" disabled={busy} onClick={() => void handleDeleteSecondaryAdmin(managed.username)}>删除账号</button>
                      </div>
                    ))}
                  </>
                )}
                {temporaryPassword && (
                  <div className="temporary-password" role="status">
                    <strong>一次性临时密码</strong>
                    <code>{temporaryPassword}</code>
                    <button className="secondary-button" type="button" onClick={() => void copyTemporaryPassword()}>复制临时密码</button>
                    <p>请通过安全方式把临时密码交给好友。此密码只显示这一次。</p>
                  </div>
                )}
                {notice && <p className="notice" role="status">{notice}</p>}
              </section>
            )}
          </>
        ) : (
          <>
            <p className="eyebrow">YOUR ENGLISH JOURNEY</p>
            <h1>让英语，慢慢成为生活的一部分。</h1>
            <p className="intro">欢迎回来，{profile.display_name || account.username}。你的故事主角是 {profile.protagonist}，英语老师是 {profile.teacher}。</p>
            <section className="foundation-card" aria-labelledby="foundation-title">
              <span className="status-dot" aria-hidden="true" />
              <div><h2 id="foundation-title">学习空间正在搭建</h2><p>后续将逐步开放诊断、情境学习与成长记录。</p></div>
            </section>
          </>
        )}
      </main>

      <nav className="bottom-nav" aria-label="主导航">
        {destinations.map((destination) => (
          <button
            className={activeTab === destination ? "nav-item nav-item-active" : "nav-item"}
            aria-current={activeTab === destination ? "page" : undefined}
            onClick={() => { setActiveTab(destination); setError(""); setNotice(""); setTemporaryPassword(""); }}
            key={destination}
          >
            {destination}
          </button>
        ))}
      </nav>
    </div>
  );
}
