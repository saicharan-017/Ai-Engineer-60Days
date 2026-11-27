import type { AuthPayload, UserProfile } from "../types";

export class ApiError extends Error {
  status: number;
  detail: string;
  fields: { field: string; message: string }[];

  constructor(status: number, detail: string, fields: { field: string; message: string }[] = []) {
    super(detail);
    this.name = "ApiError";
    this.status = status;
    this.detail = detail;
    this.fields = fields;
  }
}

let unauthorizedHandler: (() => void) | null = null;

export function setUnauthorizedHandler(handler: (() => void) | null) {
  unauthorizedHandler = handler;
}

async function parseBody(response: Response): Promise<any> {
  const text = await response.text();
  if (!text) return null;
  try {
    return JSON.parse(text);
  } catch {
    return { detail: text };
  }
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);
  if (init.body && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  headers.set("Accept", "application/json");

  let response: Response;
  try {
    response = await fetch(`/api${path}`, {
      ...init,
      headers,
      credentials: "include",
    });
  } catch {
    throw new ApiError(0, "Cannot reach the server. Check that the API is running and try again.");
  }

  const body = await parseBody(response);

  if (!response.ok) {
    if (response.status === 401 && !path.startsWith("/auth/login") && !path.startsWith("/auth/register")) {
      unauthorizedHandler?.();
    }
    const detail =
      typeof body?.detail === "string"
        ? body.detail
        : Array.isArray(body?.detail)
          ? body.detail[0]?.msg ?? "The request could not be completed"
          : body?.error?.message ?? "The request could not be completed";
    throw new ApiError(response.status, detail, body?.errors ?? []);
  }

  return body as T;
}

export const api = {
  get: <T = any>(path: string) => request<T>(path),
  post: <T = any>(path: string, body?: unknown) =>
    request<T>(path, { method: "POST", body: body === undefined ? undefined : JSON.stringify(body) }),
  patch: <T = any>(path: string, body?: unknown) =>
    request<T>(path, { method: "PATCH", body: body === undefined ? undefined : JSON.stringify(body) }),
  put: <T = any>(path: string, body?: unknown) =>
    request<T>(path, { method: "PUT", body: body === undefined ? undefined : JSON.stringify(body) }),
  del: <T = any>(path: string) => request<T>(path, { method: "DELETE" }),
};

export const authApi = {
  me: () => api.get<AuthPayload>("/auth/me"),
  providers: () => api.get<{ password: boolean; google: boolean }>("/auth/providers"),
  login: (email: string, password: string) =>
    api.post<AuthPayload>("/auth/login", { email, password }),
  register: (payload: { email: string; password: string; display_name: string; timezone?: string }) =>
    api.post<AuthPayload>("/auth/register", {
      ...payload,
      timezone: payload.timezone ?? Intl.DateTimeFormat().resolvedOptions().timeZone ?? "Asia/Kolkata",
    }),
  logout: () => api.post<{ ok: boolean }>("/auth/logout"),
  updateProfile: (payload: Partial<Pick<UserProfile, "display_name" | "target_role" | "daily_minutes" | "weekly_goal_hours" | "timezone" | "preferences">>) =>
    api.patch<AuthPayload>("/auth/profile", payload),
  changePassword: (current_password: string, new_password: string) =>
    api.post<{ ok: boolean; message: string }>("/auth/password", { current_password, new_password }),
};

export function errorMessage(error: unknown): string {
  if (error instanceof ApiError) return error.detail;
  if (error instanceof Error) return error.message;
  return "Something went wrong. Please try again.";
}
