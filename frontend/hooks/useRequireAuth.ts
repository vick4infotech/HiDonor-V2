"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { authStore } from "@/lib/auth_store";

/**
 * Redirect to /login if not authenticated.
 */
export function useRequireAuth() {
  const router = useRouter();
  useEffect(() => {
    const auth = authStore.get();
    if (!auth?.accessToken) router.replace("/login");
  }, [router]);
}
