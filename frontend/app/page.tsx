import Link from "next/link";

import { LedocHeroIllustration } from "@/components/LedocHeroIllustration";

export default function HomePage() {
  return (
    <main className="relative min-h-screen bg-white pb-24">
      <section className="relative pb-8 pt-2 md:pb-12">
        <LedocHeroIllustration />

        <div className="relative z-[2] mx-auto max-w-3xl px-6 text-center">
          <p className="animate-fade-up mb-3 text-xs uppercase tracking-[0.28em] text-ink-muted opacity-0 [animation-delay:60ms]">
            Legal intelligence
          </p>
          <h1 className="animate-fade-up font-display text-4xl font-semibold leading-tight tracking-tight text-brand opacity-0 [animation-delay:120ms] md:text-5xl">
            Decide on documents before they decide on you
          </h1>
          <p className="animate-fade-up mx-auto mt-5 max-w-xl text-base text-ink-secondary opacity-0 [animation-delay:180ms]">
            Upload leases, deeds, NDAs, or clinical packets — get executive dossiers with risk signals,
            clause sense-making, and grounded answers tied to your corpus.
          </p>
          <div className="animate-fade-up mt-10 flex flex-wrap justify-center gap-4 opacity-0 [animation-delay:260ms]">
            <Link
              href="/upload"
              className="rounded-full bg-brand px-8 py-3 text-sm font-semibold text-paper shadow-[0_12px_40px_-12px_rgba(0,7,45,0.35)] transition hover:bg-ink"
            >
              Upload a document
            </Link>
            <Link
              href="/dashboard"
              className="rounded-full border border-brand/25 bg-white px-8 py-3 text-sm font-semibold text-brand hover:bg-paper-surface"
            >
              Open workspace
            </Link>
          </div>
        </div>
      </section>

      <section className="mx-auto grid max-w-6xl gap-6 px-6 md:grid-cols-3">
        {[
          {
            title: "Risk map",
            body: "Surface obligations, ambiguity, and leverage points across dense filings.",
          },
          {
            title: "Clause sense",
            body: "Plain-language cues where wording shifts economics or exposure.",
          },
          {
            title: "Grounded Q&A",
            body: "Ask questions scoped to the packet — answers anchored to extracted text.",
          },
        ].map((card, i) => (
          <div
            key={card.title}
            className="glass-panel animate-fade-up p-8 opacity-0"
            style={{ animationDelay: `${320 + i * 80}ms` }}
          >
            <h2 className="font-display text-xl text-ink">{card.title}</h2>
            <p className="mt-3 text-sm leading-relaxed text-ink-secondary">{card.body}</p>
          </div>
        ))}
      </section>
    </main>
  );
}
