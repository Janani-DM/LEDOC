"use client";

import { useAuth } from "@clerk/nextjs";
import Link from "next/link";
import { useEffect, useState } from "react";

import { authorizedFetch } from "@/lib/api";

type Doc = {
  id: string;
  filename: string;
  document_type: string | null;
  status: string;
  risk_score?: number | null;
  report_id?: string | null;
};

type Props = {
  heading?: string;
  subheading?: string;
};

export function DocList({ heading, subheading }: Props) {
  const { getToken, isLoaded, isSignedIn } = useAuth();
  const [docs, setDocs] = useState<Doc[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!isLoaded || !isSignedIn) return;
    let cancelled = false;

    (async () => {
      try {
        const token = await getToken();
        const res = await authorizedFetch(token, "/documents");
        if (!res.ok) throw new Error(await res.text());
        const data = await res.json();
        if (!cancelled) setDocs(data.documents ?? []);
      } catch (e: unknown) {
        if (!cancelled) setError(e instanceof Error ? e.message : String(e));
      }
    })();

    return () => {
      cancelled = true;
    };
  }, [getToken, isLoaded, isSignedIn]);

  if (!isLoaded) {
    return (
      <p className="rounded-xl border border-brand/10 bg-paper-surface p-8 text-ink-secondary">Loading…</p>
    );
  }

  if (!isSignedIn) {
    return (
      <main className="glass-panel p-10">
        <p className="text-ink-secondary">
          Please <Link href="/auth/sign-in" className="font-medium text-brand underline">sign in</Link>{" "}
          to view documents.
        </p>
      </main>
    );
  }

  return (
    <main className="mx-auto flex max-w-5xl flex-col gap-6 px-6 py-10">
      <header className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <p className="text-sm uppercase tracking-[0.2em] text-ink-muted">My workspace</p>
          {heading ? (
            <>
              <h1 className="font-display text-3xl text-ink">{heading}</h1>
              {subheading && <p className="mt-2 text-sm text-ink-secondary">{subheading}</p>}
            </>
          ) : null}
        </div>
        <div className="flex gap-3 text-sm">
          <Link href="/upload" className="rounded-lg bg-ink px-4 py-2 text-paper hover:bg-brand">
            Upload
          </Link>
          <Link href="/vault" className="rounded-lg border border-ink/30 px-4 py-2 hover:bg-paper-surface">
            Vault
          </Link>
          <Link href="/dashboard" className="rounded-lg border border-ink/30 px-4 py-2 hover:bg-paper-surface">
            Dashboard
          </Link>
        </div>
      </header>

      {error && (
        <p className="rounded-xl border border-red-200 bg-red-50 p-3 text-sm text-red-800">{error}</p>
      )}

      <section className="space-y-4">
        <h2 className="text-lg font-semibold text-ink">Documents</h2>
        {docs.length === 0 && (
          <p className="text-sm text-ink-secondary">No uploads yet. Start with an upload.</p>
        )}
        <ul className="divide-y divide-brand/10 rounded-xl border border-brand/10 bg-white">
          {docs.map((d) => (
            <li key={d.id} className="flex flex-wrap items-center justify-between gap-3 px-4 py-3">
              <div>
                <p className="font-medium text-ink">{d.filename}</p>
                <p className="text-xs text-ink-muted">
                  {d.document_type ?? "generic"} · {d.status}
                  {typeof d.risk_score === "number" ? ` · risk ${d.risk_score}` : ""}
                </p>
              </div>
              {d.report_id ? (
                <Link href={`/report/${d.report_id}`} className="text-sm font-medium text-brand underline">
                  View report
                </Link>
              ) : (
                <span className="text-xs text-ink-muted">Report pending</span>
              )}
            </li>
          ))}
        </ul>
      </section>
    </main>
  );
}
