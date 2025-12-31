"use client";

import { useEffect, useState } from "react";
import { Card, Button, TextArea } from "@/components/ui";
import { useRequireAuth } from "@/hooks/useRequireAuth";
import { useProposals } from "@/hooks/useProposals";
import { useDonors } from "@/hooks/useDonors";
import { useDocuments } from "@/hooks/useDocuments";

export default function ProposalsPage() {
  useRequireAuth();
  const proposals = useProposals();
  const donors = useDonors();
  const docs = useDocuments();

  const [donorId, setDonorId] = useState<string>("");
  const [docId, setDocId] = useState<string>("");
  const [guidance, setGuidance] = useState<string>("");
  const [jobId, setJobId] = useState<string | null>(null);
  const [proposalId, setProposalId] = useState<string | null>(null);
  const [jobStatus, setJobStatus] = useState<Record<string, string> | null>(null);
  const [generated, setGenerated] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!donorId && donors.list.data?.[0]?.id) setDonorId(donors.list.data[0].id);
  }, [donors.list.data, donorId]);

  useEffect(() => {
    if (!docId && docs.list.data?.[0]?.id) setDocId(docs.list.data[0].id);
  }, [docs.list.data, docId]);

  async function onGenerate() {
    setError(null);
    setGenerated(null);

    if (!donorId) return setError("Select a donor first.");
    if (!docId) return setError("Select a document first.");

    try {
      const res = await proposals.generate.mutateAsync({ donor_id: donorId, document_id: docId, guidance: guidance || undefined });
      setJobId(res.job_id);
      setProposalId(res.proposal_id);
      setJobStatus({ status: res.status });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Generation failed");
    }
  }

  // Poll job status and load final proposal when done.
  useEffect(() => {
    if (!jobId || !proposalId) return;
    let stopped = false;
    const t = setInterval(async () => {
      if (stopped) return;
      try {
        const status = await proposals.getJob(jobId);
        setJobStatus(status);
        if (status.status === "done") {
          const p = await proposals.getProposal(proposalId);
          setGenerated(p.content);
          clearInterval(t);
        }
        if (status.status === "failed") {
          setError(status.error ?? "Failed");
          clearInterval(t);
        }
      } catch {
        // ignore transient errors
      }
    }, 1500);

    return () => {
      stopped = true;
      clearInterval(t);
    };
  }, [jobId, proposalId, proposals]);

  return (
    <div className="space-y-6">
      <Card>
        <h1 className="text-xl font-semibold">Proposals</h1>
        <p className="mt-1 text-sm text-slate-600">Generate donor-specific proposal letters.</p>

        <div className="mt-4 grid gap-3 sm:grid-cols-2">
          <div>
            <label className="text-sm font-medium text-slate-700">Donor</label>
            <select
              className="mt-1 w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm"
              value={donorId}
              onChange={(e) => setDonorId(e.target.value)}
            >
              {(donors.list.data ?? []).map((d) => (
                <option key={d.id} value={d.id}>
                  {d.name}
                </option>
              ))}
            </select>
            {!donors.list.data?.length ? (
              <p className="mt-2 text-xs text-slate-500">No donors yet. Discover donors first.</p>
            ) : null}
          </div>

          <div>
            <label className="text-sm font-medium text-slate-700">Document</label>
            <select
              className="mt-1 w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm"
              value={docId}
              onChange={(e) => setDocId(e.target.value)}
            >
              {(docs.list.data ?? []).map((d) => (
                <option key={d.id} value={d.id}>
                  {d.filename}
                </option>
              ))}
            </select>
            {!docs.list.data?.length ? (
              <p className="mt-2 text-xs text-slate-500">No documents yet. Add one first.</p>
            ) : null}
          </div>

          <div className="sm:col-span-2">
            <label className="text-sm font-medium text-slate-700">Guidance (optional)</label>
            <TextArea
              className="mt-1"
              rows={4}
              value={guidance}
              onChange={(e) => setGuidance(e.target.value)}
              placeholder="Any context or emphasis for this proposal..."
            />
          </div>

          <div className="sm:col-span-2">
            <Button onClick={onGenerate} disabled={proposals.generate.isPending}>
              {proposals.generate.isPending ? "Starting..." : "Generate proposal"}
            </Button>
            {jobId ? (
              <p className="mt-2 text-sm">
                Job <span className="font-mono">{jobId}</span>: <span className="font-medium">{jobStatus?.status}</span>
              </p>
            ) : null}
            {error ? <p className="mt-2 text-sm text-red-600">{error}</p> : null}
          </div>
        </div>
      </Card>

      {generated ? (
        <Card>
          <h2 className="text-base font-semibold">Generated letter</h2>
          <pre className="mt-3 whitespace-pre-wrap text-sm leading-6 text-slate-800">{generated}</pre>
        </Card>
      ) : null}

      <Card>
        <h2 className="text-base font-semibold">Saved proposals</h2>
        {proposals.list.isLoading ? (
          <p className="mt-3 text-sm">Loading…</p>
        ) : proposals.list.error ? (
          <p className="mt-3 text-sm text-red-600">{(proposals.list.error as Error).message}</p>
        ) : proposals.list.data?.length ? (
          <ul className="mt-3 divide-y divide-slate-200">
            {proposals.list.data.map((p) => (
              <li key={p.id} className="py-3 text-sm">
                <div className="font-medium">Proposal {p.id.slice(0, 8)}…</div>
                <div className="text-xs text-slate-500">Status: {p.status}</div>
              </li>
            ))}
          </ul>
        ) : (
          <p className="mt-3 text-sm text-slate-600">No proposals yet.</p>
        )}
      </Card>
    </div>
  );
}
