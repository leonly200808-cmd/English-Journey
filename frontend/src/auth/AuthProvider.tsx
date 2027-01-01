import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import {
  AuthApiError, bootstrap as bootstrapRequest, changePassword as changePasswordRequest,
  checkBackend, clearStoredToken, getCurrentUser, login as loginRequest,
  logout as logoutRequest, readStoredToken, register as registerRequest, saveStoredToken,
  type AuthUser
} from "./client";

type AuthStatus = "checking" | "authenticated" | "unauthenticated" | "unavailable";
type AuthContextValue = {
  token: string;
  user: AuthUser | null;
  status: AuthStatus;
  error: string;
  notice: string;
  setupRequired: boolean;
  busy: boolean;
  login: (username: string, password: string) => Promise<void>;
  register: (username: string, password: string) => Promise<void>;
  bootstrap: (password: string, confirmation: string) => Promise<void>;
  logout: () => Promise<void>;
  changePassword: (currentPassword: string, newPassword: string) => Promise<void>;
  retry: () => void;
  clearNotice: () => void;
};

const AuthContext = createContext<AuthContextValue | null>(null);

export default function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState(() => readStoredToken());
  const [user, setUser] = useState<AuthUser | null>(null);
  const [status, setStatus] = useState<AuthStatus>("checking");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [setupRequired, setSetupRequired] = useState(false);
  const [busy, setBusy] = useState(false);
  const [retryCount, setRetryCount] = useState(0);

  useEffect(() => {
    let active = true;
    async function restore() {
      setStatus("checking");
      setError("");
      try {
        const health = await checkBackend();
        if (!token) {
          if (active) {
            setSetupRequired(health.setupRequired);
            setUser(null);
            setStatus("unauthenticated");
          }
          return;
        }
        try {
          const account = await getCurrentUser(token);
          if (active) {
            setUser(account);
            setStatus("authenticated");
          }
        } catch (cause) {
          if (cause instanceof AuthApiError && cause.status === 401) {
            clearStoredToken();
            if (active) {
              setToken("");
              setUser(null);
              setStatus("unauthenticated");
              setNotice("登录状态已失效，请重新登录。");
            }
            return;
          }
          throw cause;
        }
      } catch (cause) {
        if (!active) return;
        setStatus("unavailable");
        setError(cause instanceof Error ? cause.message : "暂时无法连接 English Journey 服务。");
      }
    }
    void restore();
    return () => { active = false; };
  }, [token, retryCount]);

  const login = useCallback(async (username: string, password: string) => {
    setBusy(true);
    setError("");
    try {
      const result = await loginRequest(username.trim(), password);
      saveStoredToken(result.access_token);
      setToken(result.access_token);
      setUser(result.user);
      setNotice("");
      setStatus("authenticated");
    } finally {
      setBusy(false);
    }
  }, []);

  const register = useCallback(async (username: string, password: string) => {
    setBusy(true);
    setError("");
    try {
      await registerRequest(username.trim(), password);
    } finally {
      setBusy(false);
    }
  }, []);

  const bootstrap = useCallback(async (password: string, confirmation: string) => {
    setBusy(true);
    setError("");
    try {
      const result = await bootstrapRequest(password, confirmation);
      saveStoredToken(result.access_token);
      setToken(result.access_token);
      setUser(result.user);
      setStatus("authenticated");
      setNotice("");
    } finally {
      setBusy(false);
    }
  }, []);

  const logout = useCallback(async () => {
    const activeToken = token;
    try {
      if (activeToken) await logoutRequest(activeToken);
    } catch {
      // Local logout must still work when the backend is offline.
    }
    clearStoredToken();
    setToken("");
    setUser(null);
    setStatus("unauthenticated");
    setError("");
    setNotice("");
  }, [token]);

  const changePassword = useCallback(async (currentPassword: string, newPassword: string) => {
    if (!token) throw new Error("登录状态已失效，请重新登录。");
    setBusy(true);
    try {
      await changePasswordRequest(token, currentPassword, newPassword);
      clearStoredToken();
      setToken("");
      setUser(null);
      setStatus("unauthenticated");
      setNotice("密码修改成功，请使用新密码重新登录。");
    } finally {
      setBusy(false);
    }
  }, [token]);

  const retry = useCallback(() => setRetryCount(value => value + 1), []);
  const clearNotice = useCallback(() => setNotice(""), []);
  const value = useMemo(() => ({
    token, user, status, error, notice, setupRequired, busy,
    login, register, bootstrap, logout, changePassword, retry, clearNotice
  }), [token, user, status, error, notice, setupRequired, busy, login, register, bootstrap, logout, changePassword, retry, clearNotice]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth must be used inside AuthProvider");
  return context;
}
