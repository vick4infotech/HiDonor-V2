"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/lib/api";
import type { ProposalOut, JobStatus } from "@/types/api";

export function useProposals() {
  const qc = useQueryClient();

  const list = useQuery({
    queryKey: ["proposals"],
    queryFn: () => apiFetch<ProposalOut[]>("/proposals")
  });

  const generate = useMutation({
    mutationFn: (input: { donor_id: string; document_id: string; guidance?: string }) =>
      apiFetch<{ job_id: string; proposal_id: string; status: string }>("/proposals/generate", {
        method: "POST",
        json: input
      }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["proposals"] })
  });

  const getJob = (jobId: string) => apiFetch<JobStatus>(`/proposals/jobs/${jobId}`);

  const getProposal = (proposalId: string) => apiFetch<ProposalOut>(`/proposals/${proposalId}`);

  return { list, generate, getJob, getProposal };
}
