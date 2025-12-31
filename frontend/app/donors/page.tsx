"use client";

import { useEffect, useState } from "react";
import { Card, Button, Input } from "@/components/ui";
import { useRequireAuth } from "@/hooks/useRequireAuth";
import { useDonors } from "@/hooks/useDonors";
import { useDocuments } from "@/hooks/useDocuments";

export default function DonorsPage() {
  useRequireAuth();
  const donors = useDonors();
  const docs = useDocuments();

  const [sectors, setSectors] = useState("Health, Education");
  const [names, setNames] = useState("");
  const [docId, setDocId] = useState<string>("");
  const [jobId, setJobId] = useState<string | null>(null);
  const [jobStatus, setJobStatus] = useState<Record<string, string> | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!docId && docs.list.data?.[0]?.id) setDocId(docs.list.data[0].id);
  }, [docs.list.data, docId]);

  async function onDiscover(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    try {
      await donors.discover.mutateAsync({
        sectors: sectors.split(",").map((s) => s.trim()).filter(Boolean),
        donor_names: names.split(",").map((s) => s.trim()).filter(Boolean),
        max_results: 8
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Discovery failed");
    }
  }

  async function startAnalysis(donorId: string) {
    if (!docId) {
      setError("Upload or paste a document first.");
      return;
    }
    setError(null);
    const res = await donors.startAnalysis.mutateAsync({ donorId, documentId: docId });
    setJobId(res.job_id);
    setJobStatus({ status: res.status });
  }

  // Poll job status when jobId is present.
  useEffect(() => {
    if (!jobId) return;
    let stopped = false;
    const t = setInterval(async () => {
      if (stopped) return;
      try {
        const status = await donors.getJob(jobId);
        setJobStatus(status);
        if (status.status === "done" || status.status === "failed") {
          clearInterval(t);
        }
      } catch {
        // ignore transient poll errors
      }
    }, 1500);

    return () => {
      stopped = true;
      clearInterval(t);
    };
  }, [jobId, donors]);

  return (
    <div className="space-y-6">
      <Card>
        <h1 className="text-xl font-semibold">Donors</h1>
        <p className="mt-1 text-sm text-slate-600">Discover donors and run gap analysis against your documents.</p>

        <form className="mt-4 grid gap-3 sm:grid-cols-2" onSubmit={onDiscover}>
          <div>
            <label className="text-sm font-medium text-slate-700">Sectors (comma-separated)</label>
            <Input value={sectors} onChange={(e) => setSectors(e.target.value)} />
          </div>
          <div>
            <label className="text-sm font-medium text-slate-700">Specific donor names (optional)</label>
            <Input value={names} onChange={(e) => setNames(e.target.value)} placeholder="e.g., Gates Foundation" />
          </div>
          <div className="sm:col-span-2">
            <Button disabled={donors.discover.isPending} type="submit">
              {donors.discover.isPending ? "Searching..." : "Discover donors"}
            </Button>
          </div>
        </form>

        {error ? <p className="mt-3 text-sm text-red-600">{error}</p> : null}
      </Card>

      <Card>
        <h2 className="text-base font-semibold">Analysis settings</h2>
        <p className="mt-1 text-sm text-slate-600">Choose a document to analyze against donor requirements.</p>

        <div className="mt-3">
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
            <p className="mt-2 text-xs text-slate-500">No documents yet. Add one on the Documents page.</p>
          ) : null}
        </div>

        {jobId ? (
          <p className="mt-3 text-sm">
            Job <span className="font-mono">{jobId}</span>: <span className="font-medium">{jobStatus?.status}</span>
          </p>
        ) : null}
      </Card>

      <Card>
        <h2 className="text-base font-semibold">Known donors</h2>
        {donors.list.isLoading ? (
          <p className="mt-3 text-sm">Loading…</p>
        ) : donors.list.error ? (
          <p className="mt-3 text-sm text-red-600">{(donors.list.error as Error).message}</p>
        ) : donors.list.data?.length ? (
          <ul className="mt-3 divide-y divide-slate-200">
            {donors.list.data.map((d) => (
              <li key={d.id} className="flex flex-col gap-2 py-3 sm:flex-row sm:items-center sm:justify-between">
                <div>
                  <div className="text-sm font-medium">{d.name}</div>
                  <div className="text-xs text-slate-500">
                    {d.sector ?? "—"} {d.website ? `• ${d.website}` : ""}
                  </div>
                </div>
                <Button variant="secondary" onClick={() => startAnalysis(d.id)} disabled={donors.startAnalysis.isPending}>
                  Start analysis
                </Button>
              </li>
            ))}
          </ul>
        ) : (
          <p className="mt-3 text-sm text-slate-600">No donors yet. Use “Discover donors”.</p>
        )}
      </Card>
    </div>
  );
}
