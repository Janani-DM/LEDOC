import type { ReactNode } from "react";

import { ConfigureClerkCard } from "@/components/ConfigureClerkCard";

export function RequiresClerk({ children }: { children: ReactNode }) {
  if (!process.env.NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY) {
    return <ConfigureClerkCard />;
  }
  return <>{children}</>;
}
