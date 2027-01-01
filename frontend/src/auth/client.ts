export type AuthUser = { id: number; username: string; role: string; is_active: boolean };
export type AuthResponse = { access_token: string; token_type: "bearer"; user: AuthUser };

export class AuthApiError extends Error {
  status: number;
  requestId?: string;
  constructor(message: string, status: number, requestId?: string) {
    super(message);
    this.name = "AuthApiError";
    this.status = status;
    this.requestId = requestId;
  }
}

const TOKEN_KEY = "ej_token";
export const AUTH_API_FINGERPRINT = "english-journey-api-0.4.0-auth-core-v1";

export function readStoredToken(): string {
  return window.localStorage.getItem(TOKEN_KEY) || "";
}

export function saveStoredToken(token: string): void {
  window.localStorage.setItem(TOKEN_KEY, token);
}

export function clearStoredToken(): void {
  window.localStorage.removeItem(TOKEN_KEY);
}

async function readJson(response: Response): Promise<Record<string, unknown>> {
  return await response.json().catch(() => ({})) as Record<string, unknown>;
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers || {});
  if (init.body && !headers.has("Content-Type")) headers.set("Content-Type", "application/json");
  const response = await fetch(path, { ...init, headers });
  const body = await readJson(response);
  if (!response.ok) {
    const detail = typeof body.detail === "string" ? body.detail : "请求失败，请稍后重试。";
    throw new AuthApiError(detail, response.status, response.headers.get("X-Request-ID") || undefined);
  }
  return body as T;
}

export async function checkBackend(): Promise<void> {
  const controller = new AbortController();
  const timeout = window.setTimeout(() => controller.abort(), 5000);
  let response: Response;
  let health: Record<string, unknown>;
  try {
    response = await fetch("/api/health", { signal: controller.signal, cache: "no-store" });
    // Keep the same deadline active while reading the response body, not just
    // until headers arrive. A stalled body must not leave the UI checking forever.
    health = await response.json() as Record<string, unknown>;
  } catch (cause) {
    if (cause instanceof Error && cause.name === "AbortError") {
      throw new AuthApiError("连接后端超时（5 秒）。请检查本机服务是否启动；账号数据没有被修改。", 408);
    }
    throw new AuthApiError("无法连接或读取 English Journey 后端。请确认桌面启动器已启动服务；账号数据没有被修改。", 0);
  } finally {
    window.clearTimeout(timeout);
  }

  if (!response.ok) {
    throw new AuthApiError(typeof health.detail === "string" ? health.detail : "后端健康检查失败。", response.status);
  }
  if (health.app !== "English Journey" || health.api_fingerprint !== AUTH_API_FINGERPRINT) {
    throw new AuthApiError("检测到旧版或不匹配的后端服务。请使用 English Journey 最新启动方式重新启动；本次没有发送登录或注册请求。", 409);
  }
}

export function login(username: string, password: string): Promise<AuthResponse> {
  return request<AuthResponse>("/api/auth/login", {
    method: "POST",
    body: JSON.stringify({ username, password })
  });
}

export function register(username: string, password: string): Promise<AuthUser> {
  return request<AuthUser>("/api/auth/register", {
    method: "POST",
    body: JSON.stringify({ username, password })
  });
}

export function getCurrentUser(token: string): Promise<AuthUser> {
  return request<AuthUser>("/api/auth/me", { headers: { Authorization: "Bearer " + token } });
}

export function logout(token: string): Promise<{ ok: boolean }> {
  return request<{ ok: boolean }>("/api/auth/logout", {
    method: "POST",
    headers: { Authorization: "Bearer " + token }
  });
}

export function changePassword(token: string, currentPassword: string, newPassword: string): Promise<{ ok: boolean; message: string }> {
  return request<{ ok: boolean; message: string }>("/api/auth/change-password", {
    method: "POST",
    headers: { Authorization: "Bearer " + token },
    body: JSON.stringify({ current_password: currentPassword, new_password: newPassword })
  });
}
