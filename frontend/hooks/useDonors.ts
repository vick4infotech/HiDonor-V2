"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/lib/api";
import type { DonorOut, JobStatus } from "@/types/api";

export function useDonors() {
  const qc = useQueryClient();

  const list = useQuery({
    queryKey: ["donors"],
    queryFn: () => apiFetch<DonorOut[]>("/donors")
  });

  const discover = useMutation({
    mutationFn: (input: { sectors: string[]; donor_names: string[]; max_results: number }) =>
      apiFetch<DonorOut[]>("/donors/discover", { method: "POST", json: input }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["donors"] })
  });

  const startAnalysis = useMutation({
    mutationFn: (input: { donorId: string; documentId: string }) =>
      apiFetch<{ job_id: string; status: string }>(`/donors/${input.donorId}/analysis/start?document_id=${input.documentId}`, {
        method: "POST"
      })
  });

  const getJob = (jobId: string) =>
    apiFetch<JobStatus>(`/donors/analysis/jobs/${jobId}`);

  return { list, discover, startAnalysis, getJob };
}
