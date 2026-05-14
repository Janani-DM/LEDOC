import { ClerkProvider } from "@clerk/nextjs";
import type { Metadata } from "next";
import { Playfair_Display, Inter } from "next/font/google";
import type { ReactNode } from "react";

import "./globals.css";

import { DevKeyWarning } from "@/components/DevKeyWarning";
import { SiteNavClerk } from "@/components/SiteNavClerk";
import { SiteNavPlain } from "@/components/SiteNavPlain";
import { validateClerkEnvironment } from "@/lib/clerk-check";

const playfair = Playfair_Display({
  subsets: ["latin"],
  variable: "--font-playfair",
});

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-inter",
});

export const metadata: Metadata = {
  title: "Le'Doc — Decide on documents before they decide on you",
  description:
    "Turn leases, deeds, NDAs, and clinical packets into executive dossiers — risk mapped, clauses explained, grounded Q&A.",
};

export default function RootLayout({
  children,
}: Readonly<{ children: ReactNode }>) {
  // Validate Clerk environment on each render
  validateClerkEnvironment();
  
  const clerkPk = process.env.NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY;

  return (
    <html lang="en" className={`${playfair.variable} ${inter.variable}`}>
      <body className={`${inter.className} font-sans text-black antialiased`}>
        <DevKeyWarning />
        {clerkPk ? (
          <ClerkProvider publishableKey={clerkPk}>
            <SiteNavClerk />
            {children}
          </ClerkProvider>
        ) : (
          <>
            <SiteNavPlain />
            {children}
          </>
        )}
      </body>
    </html>
  );
}
