import Link from "next/link";

/** Same chrome as Clerk nav, without auth controls — used when Clerk env is not configured (e.g. CI build). */
export function SiteNavPlain() {
  return (
    <header className="sticky top-6 z-50 px-4">
      <nav className="mx-auto flex max-w-6xl items-center justify-between gap-3 rounded-full border border-brand/12 bg-white/90 px-4 py-2 shadow-[0_8px_40px_-12px_rgba(0,7,45,0.12)] backdrop-blur-xl md:px-7 md:py-3">
        <Link href="/" className="font-display text-lg font-semibold tracking-tight text-brand">
          Le&apos;Doc
        </Link>
        <div className="flex flex-wrap items-center gap-4 text-sm text-ink-secondary">
          <Link href="/dashboard" className="hover:text-ink">
            Dashboard
          </Link>
          <Link href="/upload" className="hover:text-ink">
            Upload
          </Link>
          <Link href="/vault" className="hover:text-ink">
            Vault
          </Link>
          <span className="rounded-full border border-amber-300 bg-amber-50 px-3 py-1 text-xs text-amber-950">
            Add Clerk keys in .env.local
          </span>
        </div>
      </nav>
    </header>
  );
}
