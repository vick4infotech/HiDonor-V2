"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/lib/api";
import type { DocumentOut } from "@/types/api";

export function useDocuments() {
  const qc = useQueryClient();

  const list = useQuery({
    queryKey: ["documents"],
    queryFn: () => apiFetch<DocumentOut[]>("/ngos/documents")
  });

  const paste = useMutation({
    mutationFn: (input: { filename: string; text: string }) =>
      apiFetch<DocumentOut>("/ngos/documents/paste", { method: "POST", json: input }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["documents"] })
  });

  const upload = useMutation({
    mutationFn: async (file: File) => {
      const auth = (await import("@/lib/auth_store")).authStore.get();
      const headers = new Headers();
      if (auth?.accessToken) headers.set("Authorization", `Bearer ${auth.accessToken}`);
      const form = new FormData();
      form.append("file", file);
      const res = await fetch(`${(await import('@/lib/env')).API_BASE_URL}/ngos/documents/upload`, {
        method: "POST",
        headers,
        body: form
      });
      if (!res.ok) {
        const msg = await res.text();
        throw new Error(msg);
      }
      return (await res.json()) as DocumentOut;
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: ["documents"] })
  });

  return { list, paste, upload };
}
