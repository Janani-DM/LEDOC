import { SignIn } from "@clerk/nextjs";

import { RequiresClerk } from "@/components/RequiresClerk";

export default function SignInPage() {
  return (
    <RequiresClerk>
      <div className="flex min-h-[calc(100vh-6rem)] flex-col items-center justify-center bg-paper-surface px-4 py-12">
        <SignIn
          appearance={{
            elements: {
              rootBox: "mx-auto",
              card: "glass-panel shadow-[0_24px_80px_-24px_rgba(0,7,45,0.12)]",
            },
          }}
          fallbackRedirectUrl="/dashboard"
        />
      </div>
    </RequiresClerk>
  );
}
