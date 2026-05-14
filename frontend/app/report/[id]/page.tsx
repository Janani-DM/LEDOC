import { ReportView } from "@/components/ReportView";
import { RequiresClerk } from "@/components/RequiresClerk";

type Props = { params: Promise<{ id: string }> };

export default async function ReportPage({ params }: Props) {
  const { id } = await params;
  return (
    <RequiresClerk>
      <ReportView reportId={id} />
    </RequiresClerk>
  );
}
