"use client";

import { Card } from "@/components/ui";
import { useRequireAuth } from "@/hooks/useRequireAuth";
import { useNgo } from "@/hooks/useNgo";

export default function DashboardPage() {
  useRequireAuth();
  const ngo = useNgo();

  return (
    <div className="space-y-6">
      <Card>
        <h1 className="text-xl font-semibold">Dashboard</h1>
        <p className="mt-1 text-sm text-slate-600">Your NGO workspace.</p>

        {ngo.isLoading ? (
          <p className="mt-4 text-sm">Loading…</p>
        ) : ngo.error ? (
          <p className="mt-4 text-sm text-red-600">{(ngo.error as Error).message}</p>
        ) : (
          <div className="mt-4 space-y-1 text-sm">
            <p>
              <span className="font-medium">NGO:</span> {ngo.data?.name}
            </p>
            <p>
              <span className="font-medium">Sector:</span> {ngo.data?.sector ?? "—"}
            </p>
          </div>
        )}
      </Card>

      <div className="grid gap-4 sm:grid-cols-3">
        <Card>
          <h2 className="text-base font-semibold">1) Upload documents</h2>
          <p className="mt-1 text-sm text-slate-600">Add a concept note, strategy, or org profile.</p>
          <a className="mt-4 inline-block text-sm font-medium underline" href="/documents">
            Go to Documents →
          </a>
        </Card>
        <Card>
          <h2 className="text-base font-semibold">2) Discover donors</h2>
          <p className="mt-1 text-sm text-slate-600">Search donors by sector or by name.</p>
          <a className="mt-4 inline-block text-sm font-medium underline" href="/donors">
            Go to Donors →
          </a>
        </Card>
        <Card>
          <h2 className="text-base font-semibold">3) Generate proposals</h2>
          <p className="mt-1 text-sm text-slate-600">Draft donor-specific proposal letters.</p>
          <a className="mt-4 inline-block text-sm font-medium underline" href="/proposals">
            Go to Proposals →
          </a>
        </Card>
      </div>
    </div>
  );
}
