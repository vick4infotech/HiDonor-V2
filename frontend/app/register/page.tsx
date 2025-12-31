"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Card, Button, Input, TextArea } from "@/components/ui";
import { useAuth } from "@/hooks/useAuth";

export default function RegisterPage() {
  const { register, loading } = useAuth();
  const router = useRouter();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [ngoName, setNgoName] = useState("");
  const [ngoSector, setNgoSector] = useState("");
  const [ngoDesc, setNgoDesc] = useState("");
  const [error, setError] = useState<string | null>(null);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    try {
      await register({
        email,
        password,
        ngo_name: ngoName,
        ngo_sector: ngoSector || undefined,
        ngo_description: ngoDesc || undefined
      });
      router.push("/dashboard");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Registration failed");
    }
  }

  return (
    <div className="mx-auto max-w-md">
      <Card>
        <h1 className="text-xl font-semibold">Create account</h1>
        <p className="mt-1 text-sm text-slate-600">Register your NGO and start drafting donor-ready proposals.</p>

        <form className="mt-6 space-y-4" onSubmit={onSubmit}>
          <div>
            <label className="text-sm font-medium text-slate-700">Email</label>
            <Input value={email} onChange={(e) => setEmail(e.target.value)} type="email" required />
          </div>

          <div>
            <label className="text-sm font-medium text-slate-700">Password</label>
            <Input value={password} onChange={(e) => setPassword(e.target.value)} type="password" required />
            <p className="mt-1 text-xs text-slate-500">Minimum 12 characters.</p>
          </div>

          <div>
            <label className="text-sm font-medium text-slate-700">NGO name</label>
            <Input value={ngoName} onChange={(e) => setNgoName(e.target.value)} required />
          </div>

          <div>
            <label className="text-sm font-medium text-slate-700">Sector (optional)</label>
            <Input value={ngoSector} onChange={(e) => setNgoSector(e.target.value)} placeholder="e.g., Health, Education" />
          </div>

          <div>
            <label className="text-sm font-medium text-slate-700">Short description (optional)</label>
            <TextArea value={ngoDesc} onChange={(e) => setNgoDesc(e.target.value)} rows={4} />
          </div>

          {error ? <p className="text-sm text-red-600">{error}</p> : null}

          <Button disabled={loading} type="submit" className="w-full">
            {loading ? "Creating..." : "Create account"}
          </Button>

          <p className="text-center text-sm text-slate-600">
            Already have an account?{" "}
            <a className="font-medium text-slate-900 underline" href="/login">
              Login
            </a>
            .
          </p>
        </form>
      </Card>
    </div>
  );
}
