import { DocList } from "@/components/DocList";
import { RequiresClerk } from "@/components/RequiresClerk";

export default function VaultPage() {
  return (
    <RequiresClerk>
      <DocList heading="Vault" subheading="Every saved PDF/DOCX and its dossier lives here." />
    </RequiresClerk>
  );
}
