export function ConfigureClerkCard() {
  return (
    <div className="mx-auto max-w-lg px-6 py-16 text-center">
      <p className="font-display text-xl text-ink">Clerk is not configured</p>
      <p className="mt-3 text-sm text-ink-secondary">
        Copy <code className="rounded bg-paper-surface px-1">frontend/.env.example</code> to{" "}
        <code className="rounded bg-paper-surface px-1">.env.local</code> and add your keys from{" "}
        <a href="https://dashboard.clerk.com" className="font-medium text-brand underline">
          Clerk dashboard
        </a>
        .
      </p>
    </div>
  );
}
