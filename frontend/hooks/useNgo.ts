"use client";

import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/lib/api";
import type { NGOOut } from "@/types/api";

export function useNgo() {
  return useQuery({
    queryKey: ["ngo", "me"],
    queryFn: () => apiFetch<NGOOut>("/ngos/me")
  });
}
