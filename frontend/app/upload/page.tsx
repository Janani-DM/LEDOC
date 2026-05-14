import { RequiresClerk } from "@/components/RequiresClerk";
import { UploadForm } from "@/components/UploadForm";

export default function UploadPage() {
  return (
    <RequiresClerk>
      <div className="mx-auto max-w-2xl px-6 py-10">
        <p className="text-xs uppercase tracking-[0.2em] text-ink-muted">Ingest</p>
        <h1 className="font-display text-3xl text-ink">Upload</h1>
        <p className="mt-2 text-sm text-ink-secondary">
          Files are parsed and scored server-side; keep uploads within your org&apos;s policy.
        </p>
        <UploadForm />
      </div>
    </RequiresClerk>
  );
}
