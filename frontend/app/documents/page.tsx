"use client";

import { useState } from "react";
import { Card, Button, Input, TextArea } from "@/components/ui";
import { useRequireAuth } from "@/hooks/useRequireAuth";
import { useDocuments } from "@/hooks/useDocuments";

export default function DocumentsPage() {
  useRequireAuth();
  const { list, paste, upload } = useDocuments();

  const [filename, setFilename] = useState("pasted.txt");
  const [text, setText] = useState("");
  const [error, setError] = useState<string | null>(null);

  async function onPaste(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    try {
      await paste.mutateAsync({ filename, text });
      setText("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Paste failed");
    }
  }

  async function onUpload(file: File | null) {
    if (!file) return;
    setError(null);
    try {
      await upload.mutateAsync(file);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    }
  }

  return (
    <div className="space-y-6">
      <Card>
        <h1 className="text-xl font-semibold">Documents</h1>
        <p className="mt-1 text-sm text-slate-600">Upload or paste NGO documents for analysis.</p>

        <div className="mt-4 flex flex-col gap-2 sm:flex-row sm:items-center">
          <Input
            type="file"
            accept=".txt,.pdf,.docx"
            onChange={(e) => onUpload(e.target.files?.item(0) ?? null)}
          />
          <p className="text-xs text-slate-500">Allowed: .txt, .pdf, .docx (max 5MB).</p>
        </div>

        {error ? <p className="mt-2 text-sm text-red-600">{error}</p> : null}
      </Card>

      <Card>
        <h2 className="text-base font-semibold">Paste text</h2>
        <form className="mt-4 space-y-3" onSubmit={onPaste}>
          <div>
            <label className="text-sm font-medium text-slate-700">Filename</label>
            <Input value={filename} onChange={(e) => setFilename(e.target.value)} />
          </div>
          <div>
            <label className="text-sm font-medium text-slate-700">Document text</label>
            <TextArea value={text} onChange={(e) => setText(e.target.value)} rows={10} placeholder="Paste your NGO document..." />
          </div>
          <Button disabled={paste.isPending} type="submit">
            {paste.isPending ? "Saving..." : "Save"}
          </Button>
        </form>
      </Card>

      <Card>
        <h2 className="text-base font-semibold">Saved documents</h2>
        {list.isLoading ? (
          <p className="mt-3 text-sm">Loading…</p>
        ) : list.error ? (
          <p className="mt-3 text-sm text-red-600">{(list.error as Error).message}</p>
        ) : list.data?.length ? (
          <ul className="mt-3 divide-y divide-slate-200">
            {list.data.map((d) => (
              <li key={d.id} className="py-3 text-sm">
                <div className="font-medium">{d.filename}</div>
                <div className="text-xs text-slate-500">{d.content_type}</div>
              </li>
            ))}
          </ul>
        ) : (
          <p className="mt-3 text-sm text-slate-600">No documents yet.</p>
        )}
      </Card>
    </div>
  );
}
