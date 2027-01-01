import { useState, type FormEvent } from "react";
import { AuthApiError } from "./client";
import { useAuth } from "./AuthProvider";

export default function AuthScreen() {
  const { setupRequired, busy, notice, login, register, bootstrap, clearNotice } = useAuth();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [username, setUsername] = useState("Leon");
  const [password, setPassword] = useState("");
  const [registerUsername, setRegisterUsername] = useState("");
  const [registerPassword, setRegisterPassword] = useState("");
  const [registerConfirmation, setRegisterConfirmation] = useState("");
  const [setupPassword, setSetupPassword] = useState("");
  const [setupConfirmation, setSetupConfirmation] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [formError, setFormError] = useState("");
  const [formNotice, setFormNotice] = useState("");

  function errorText(error: unknown, fallback: string) {
    if (error instanceof AuthApiError) {
      if (error.status === 429) return "尝试次数过多，请稍后再试。";
      if (error.status === 401) return "用户名或密码不正确，请检查后再试。";
      return error.message;
    }
    return error instanceof Error ? error.message : fallback;
  }

  async function submitLogin(event: FormEvent) {
    event.preventDefault();
    setFormError("");
    clearNotice();
    try {
      await login(username.trim(), password);
      setPassword("");
    } catch (error) {
      setFormError(errorText(error, "登录失败，请稍后重试。"));
    }
  }

  async function submitRegister(event: FormEvent) {
    event.preventDefault();
    setFormError("");
    setFormNotice("");
    if (registerPassword !== registerConfirmation) {
      setFormError("两次输入的密码不一致。");
      return;
    }
    if (registerPassword.length < 10) {
      setFormError("密码至少需要 10 位。");
      return;
    }
    try {
      await register(registerUsername.trim(), registerPassword);
      setUsername(registerUsername.trim());
      setPassword("");
      setRegisterUsername("");
      setRegisterPassword("");
      setRegisterConfirmation("");
      setMode("login");
      setFormNotice("注册成功！请使用刚创建的账号登录。");
    } catch (error) {
      setFormError(errorText(error, "注册失败，请稍后重试。"));
    }
  }

  async function submitBootstrap(event: FormEvent) {
    event.preventDefault();
    setFormError("");
    if (setupPassword !== setupConfirmation) {
      setFormError("两次输入的密码不一致。");
      return;
    }
    try {
      await bootstrap(setupPassword, setupConfirmation);
      setSetupPassword("");
      setSetupConfirmation("");
    } catch (error) {
      setFormError(errorText(error, "首次初始化失败，请检查后重试。"));
    }
  }

  return <main className="auth-screen"><section className="auth-card">
    <div className="brand-mark">EJ</div>
    <p className="eyebrow">A NEW CHAPTER BEGINS</p>
    <h1>English Journey</h1>
    <p className="auth-subtitle">让英语学习，成为一段真实的旅程。</p>
    {setupRequired ? <>
      <h2 className="setup-title">首次初始化</h2>
      <p className="auth-subtitle">在这台 Mac 上创建唯一的 Leon 最高管理员账号。用户名固定为 Leon，密码会安全加密保存。</p>
      <form onSubmit={submitBootstrap}>
        <label>管理员用户名<input value="Leon" readOnly /></label>
        <label>设置初始密码<div className="auth-field-row"><input type={showPassword ? "text" : "password"} value={setupPassword} onChange={event => setSetupPassword(event.target.value)} autoComplete="new-password" minLength={10} required /><button type="button" onClick={() => setShowPassword(value => !value)}>{showPassword ? "隐藏" : "显示"}</button></div></label>
        <label>再次输入密码<input type="password" value={setupConfirmation} onChange={event => setSetupConfirmation(event.target.value)} autoComplete="new-password" minLength={10} required /></label>
        <button className="primary-button" disabled={busy}>{busy ? "正在初始化…" : "创建 Leon 管理员账号"}</button>
      </form>
      <p className="muted-note">首次初始化只允许在运行服务的 Mac 本机浏览器完成。</p>
    </> : mode === "login" ? <>
      <form onSubmit={submitLogin}>
        <label>用户名<input value={username} onChange={event => setUsername(event.target.value)} autoComplete="username" autoCapitalize="none" required /></label>
        <label>密码<div className="auth-field-row"><input type={showPassword ? "text" : "password"} value={password} onChange={event => setPassword(event.target.value)} autoComplete="current-password" required /><button type="button" onClick={() => setShowPassword(value => !value)}>{showPassword ? "隐藏" : "显示"}</button></div></label>
        <button className="primary-button" disabled={busy}>{busy ? "正在登录…" : "登录 English Journey"}</button>
      </form>
      <p className="auth-form-switch">还没有账号？ <button type="button" onClick={() => { setMode("register"); setFormError(""); setFormNotice(""); clearNotice(); }}>注册新账号</button></p>
    </> : <>
      <h2 className="setup-title">创建学习账号</h2>
      <p className="auth-subtitle">注册后即可开始你的 English Journey。新账号默认是普通学习者。</p>
      <form onSubmit={submitRegister}>
        <label>用户名<input value={registerUsername} onChange={event => setRegisterUsername(event.target.value)} autoComplete="username" autoCapitalize="none" minLength={3} maxLength={32} pattern="[A-Za-z0-9_-]+" required /></label>
        <p className="muted-note">3–32 位，只能使用英文字母、数字、下划线或连字符。</p>
        <label>设置密码<div className="auth-field-row"><input type={showPassword ? "text" : "password"} value={registerPassword} onChange={event => setRegisterPassword(event.target.value)} autoComplete="new-password" minLength={10} maxLength={256} required /><button type="button" onClick={() => setShowPassword(value => !value)}>{showPassword ? "隐藏" : "显示"}</button></div></label>
        <label>再次输入密码<input type="password" value={registerConfirmation} onChange={event => setRegisterConfirmation(event.target.value)} autoComplete="new-password" minLength={10} maxLength={256} required /></label>
        <button className="primary-button" disabled={busy}>{busy ? "正在创建账号…" : "注册 English Journey"}</button>
      </form>
      <p className="auth-form-switch">已经有账号？ <button type="button" onClick={() => { setMode("login"); setFormError(""); setFormNotice(""); }}>返回登录</button></p>
    </>}
    {notice && <p className="auth-form-success" role="status">{notice}</p>}
    {formNotice && <p className="auth-form-success" role="status">{formNotice}</p>}
    {formError && <p className="auth-form-error" role="alert">{formError}</p>}
  </section></main>;
}
