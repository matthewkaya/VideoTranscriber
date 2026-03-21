import { getToken } from "@/lib/auth";

const API_BASE_URL = "/api/v1";

export async function apiRequest<T = any>(path: string, init?: RequestInit): Promise<T> {
  const token = typeof window === "undefined" ? null : getToken();
  const headers = new Headers(init?.headers ?? {});
  headers.set("Content-Type", "application/json");
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers,
    cache: "no-store",
  });

  if (!response.ok) {
    const payload = (await response.json().catch(() => null)) as { detail?: string } | null;
    throw new Error(payload?.detail ?? "Request failed.");
  }

  return (await response.json()) as T;
}
