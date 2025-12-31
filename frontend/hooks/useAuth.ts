"use client";

import { useState } from "react";
import { z } from "zod";
import { apiFetch } from "@/lib/api";
import { authStore } from "@/lib/auth_store";
import type { TokenResponse } from "@/types/api";

const RegisterSchema = z.object({
  email: z.string().email(),
  password: z.string().min(12),
  ngo_name: z.string().min(2),
  ngo_sector: z.string().optional(),
  ngo_description: z.string().optional()
});

const LoginSchema = z.object({
  email: z.string().email(),
  password: z.string().min(1)
});

export function useAuth() {
  const [loading, setLoading] = useState(false);

  async function register(input: z.infer<typeof RegisterSchema>) {
    const payload = RegisterSchema.parse(input);
    setLoading(true);
    try {
      const token = await apiFetch<TokenResponse>("/auth/register", { method: "POST", json: payload });
      authStore.set(token);
      return token;
    } finally {
      setLoading(false);
    }
  }

  async function login(input: z.infer<typeof LoginSchema>) {
    const payload = LoginSchema.parse(input);
    setLoading(true);
    try {
      const token = await apiFetch<TokenResponse>("/auth/login", { method: "POST", json: payload });
      authStore.set(token);
      return token;
    } finally {
      setLoading(false);
    }
  }

  async function logout() {
    const auth = authStore.get();
    if (!auth) return;
    setLoading(true);
    try {
      await apiFetch<{ message: string }>("/auth/logout", {
        method: "POST",
        json: { refresh_token: auth.refreshToken }
      });
    } finally {
      authStore.clear();
      setLoading(false);
    }
  }

  async function refresh() {
    const auth = authStore.get();
    if (!auth) return null;
    const token = await apiFetch<TokenResponse>("/auth/refresh", {
      method: "POST",
      json: { refresh_token: auth.refreshToken }
    });
    authStore.set(token);
    return token;
  }

  return { loading, register, login, logout, refresh };
}
