import { API_BASE_URL } from "@/lib/env";
import { authStore } from "@/lib/auth_store";

/**
 * Fetch wrapper that attaches Authorization token when present.
 * Keeps UI components clean; call from hooks/services only.
 */
export async function apiFetch<T>(
  path: string,
  init: RequestInit & { json?: unknown } = {}
): Promise<T> {
  const auth = authStore.get();
  const headers = new Headers(init.headers);

  if (auth?.accessToken) {
    headers.set("Authorization", `Bearer ${auth.accessToken}`);
  }
  if (init.json !== undefined) {
    headers.set("Content-Type", "application/json");
  }

  const res = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers,
    body: init.json !== undefined ? JSON.stringify(init.json) : init.body,
    cache: "no-store"
  });

  if (!res.ok) {
    const msg = await safeErrorMessage(res);
    throw new Error(msg);
  }
  return (await res.json()) as T;
}

async function safeErrorMessage(res: Response): Promise<string> {
  try {
    const data = await res.json();
    if (data?.detail) return String(data.detail);
    return res.statusText;
  } catch {
    return res.statusText;
  }
}
