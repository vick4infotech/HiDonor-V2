import { z } from "zod";
import type { TokenResponse, UserOut } from "@/types/api";

const StorageSchema = z.object({
  accessToken: z.string(),
  refreshToken: z.string(),
  user: z.any()
});

type StoredAuth = z.infer<typeof StorageSchema>;

const KEY = "hidonor.auth";

/**
 * Minimal token storage.
 *
 * Production note: consider switching to httpOnly cookies + CSRF protection.
 */
export const authStore = {
  get(): { accessToken: string; refreshToken: string; user: UserOut } | null {
    if (typeof window === "undefined") return null;
    const raw = window.localStorage.getItem(KEY);
    if (!raw) return null;
    try {
      const parsed = StorageSchema.parse(JSON.parse(raw)) as StoredAuth;
      return { accessToken: parsed.accessToken, refreshToken: parsed.refreshToken, user: parsed.user as UserOut };
    } catch {
      return null;
    }
  },
  set(token: TokenResponse): void {
    if (typeof window === "undefined") return;
    window.localStorage.setItem(
      KEY,
      JSON.stringify({ accessToken: token.access_token, refreshToken: token.refresh_token, user: token.user })
    );
  },
  clear(): void {
    if (typeof window === "undefined") return;
    window.localStorage.removeItem(KEY);
  }
};
