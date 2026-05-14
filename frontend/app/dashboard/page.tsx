import { DocList } from "@/components/DocList";
import { RequiresClerk } from "@/components/RequiresClerk";

async function backendHealth(): Promise<{ ok: boolean; body?: string }> {
  const raw = process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "");
  if (!raw) return { ok: false, body: "NEXT_PUBLIC_API_URL not set" };
  try {
    const res = await fetch(`${raw}/health`, { cache: "no-store" });
    const text = await res.text();
    if (!res.ok) return { ok: false, body: `${res.status} ${text}` };
    return { ok: true, body: text };
  } catch (e: unknown) {
    return { ok: false, body: e instanceof Error ? e.message : String(e) };
  }
}

export const dynamic = "force-dynamic";

export default async function DashboardPage() {
  const health = await backendHealth();

  return (
    <>
      <section className="mx-auto max-w-5xl px-6 pt-8">
        <div
          className={`rounded-xl border px-4 py-3 text-sm ${
            health.ok
              ? "border-green-200 bg-green-50 text-green-900"
              : "border-amber-200 bg-amber-50 text-amber-950"
          }`}
        >
          <strong className="font-semibold">API</strong>{" "}
          {health.ok ? "reachable" : "unreachable"}
          {health.body ? (
            <>
              {": "}
              <code className="break-all text-xs opacity-90">{health.body}</code>
            </>
          ) : null}
        </div>
      </section>
      <RequiresClerk>
        <DocList heading="Dashboard" subheading="Documents from your FastAPI backend." />
      </RequiresClerk>
    </>
  );
}
