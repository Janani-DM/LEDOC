"use client";

import { useAuth } from "@clerk/nextjs";
import Link from "next/link";
import { useEffect, useState } from "react";

import { authorizedFetch } from "@/lib/api";

type RiskItem = {
  clause: string;
  risk: string;
  severity: "high" | "medium" | "low";
};

type ClauseBreakdown = {
  title: string;
  summary: string;
  page?: number;
};

type ReportData = {
  executive_summary: string;
  plain_english_explanation: string;
  risk_score: number;
  risk_label: string;
  risk_analysis: RiskItem[];
  clause_breakdown: ClauseBreakdown[];
  missing_provisions: string[];
  recommendations: string[];
  suggested_questions: string[];
};

type TabId = "overview" | "risks" | "clauses" | "recommendations" | "questions";

const tabs: { id: TabId; label: string }[] = [
  { id: "overview", label: "Overview" },
  { id: "risks", label: "Risks" },
  { id: "clauses", label: "Clauses" },
  { id: "recommendations", label: "Recommendations" },
  { id: "questions", label: "Questions" },
];

export function ReportView({ reportId }: { reportId: string }) {
  const { getToken, isLoaded, isSignedIn } = useAuth();
  const [data, setData] = useState<{ report: ReportData; document: any } | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<TabId>("overview");

  useEffect(() => {
    if (!isLoaded || !isSignedIn) return;
    let cancelled = false;

    (async () => {
      try {
        const token = await getToken();
        const res = await authorizedFetch(token, `/report/${reportId}`);
        if (!res.ok) throw new Error(await res.text());
        const json = await res.json();
        if (!cancelled) setData(json);
      } catch (e: unknown) {
        if (!cancelled) setError(e instanceof Error ? e.message : String(e));
      }
    })();

    return () => {
      cancelled = true;
    };
  }, [getToken, isLoaded, isSignedIn, reportId]);

  if (!isLoaded) {
    return <p className="px-6 py-10 text-ink-secondary">Loading…</p>;
  }

  if (!isSignedIn) {
    return (
      <main className="mx-auto max-w-3xl px-6 py-10">
        <p className="text-ink-secondary">
          Please <Link href="/auth/sign-in" className="text-brand underline">sign in</Link> to view this report.
        </p>
      </main>
    );
  }

  if (error) {
    return (
      <main className="mx-auto max-w-3xl px-6 py-10">
        <p className="rounded-xl border border-red-200 bg-red-50 p-4 text-red-900">{error}</p>
        <Link href="/vault" className="mt-4 inline-block text-brand underline">
          ← Vault
        </Link>
      </main>
    );
  }

  if (!data) {
    return <p className="px-6 py-10 text-ink-secondary">Loading report…</p>;
  }

  const { report, document } = data;

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case "high":
        return "border-red-200 bg-red-50 text-red-900";
      case "medium":
        return "border-amber-200 bg-amber-50 text-amber-900";
      case "low":
        return "border-green-200 bg-green-50 text-green-900";
      default:
        return "border-gray-200 bg-gray-50 text-gray-900";
    }
  };

  const getRiskScoreColor = (score: number) => {
    if (score <= 25) return "text-green-600";
    if (score <= 50) return "text-amber-600";
    if (score <= 75) return "text-orange-600";
    return "text-red-600";
  };

  return (
    <main className="mx-auto max-w-6xl px-6 py-10">
      {/* Header */}
      <div className="mb-8">
        <p className="text-xs uppercase tracking-[0.2em] text-ink-muted">Document Report</p>
        <h1 className="font-display text-3xl text-ink">{document?.filename || "Report"}</h1>
        <div className="mt-4 flex items-center gap-6">
          <div className="flex items-center gap-2">
            <span className="text-sm text-ink-secondary">Risk Score:</span>
            <span className={`text-xl font-semibold ${getRiskScoreColor(report.risk_score)}`}>
              {report.risk_score}/100
            </span>
          </div>
          <div className="flex items-center gap-2">
            <span className="text-sm text-ink-secondary">Assessment:</span>
            <span className={`rounded-full px-3 py-1 text-sm font-medium ${getRiskScoreColor(report.risk_score)}`}>
              {report.risk_label}
            </span>
          </div>
        </div>
      </div>

      {/* Tab Navigation */}
      <div className="border-b border-paper-soft">
        <nav className="flex space-x-8">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`border-b-2 px-1 py-4 text-sm font-medium transition-colors ${
                activeTab === tab.id
                  ? "border-brand text-brand"
                  : "border-transparent text-ink-secondary hover:border-brand/30 hover:text-ink"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </nav>
      </div>

      {/* Tab Content */}
      <div className="mt-8">
        {activeTab === "overview" && (
          <div className="space-y-8">
            <section>
              <h2 className="font-display text-xl text-ink">Executive Summary</h2>
              <div className="glass-panel mt-4 p-6">
                <p className="leading-relaxed text-ink-secondary">
                  {report.executive_summary || "No executive summary available."}
                </p>
              </div>
            </section>

            <section>
              <h2 className="font-display text-xl text-ink">Plain English Explanation</h2>
              <div className="glass-panel mt-4 p-6">
                <p className="leading-relaxed text-ink-secondary">
                  {report.plain_english_explanation || "No plain English explanation available."}
                </p>
              </div>
            </section>
          </div>
        )}

        {activeTab === "risks" && (
          <div className="space-y-6">
            <div className="flex items-center justify-between">
              <h2 className="font-display text-xl text-ink">Risk Analysis</h2>
              <div className="text-sm text-ink-secondary">
                {report.risk_analysis?.length || 0} risk{(report.risk_analysis?.length || 0) !== 1 ? "s" : ""} identified
              </div>
            </div>

            {report.risk_analysis?.length ? (
              <div className="grid gap-6">
                {report.risk_analysis.map((risk, i) => (
                  <div key={i} className={`rounded-xl border p-6 ${getSeverityColor(risk.severity)}`}>
                    <div className="mb-3 flex items-center justify-between">
                      <span className={`rounded-full px-2 py-1 text-xs font-medium uppercase tracking-wide`}>
                        {risk.severity} Risk
                      </span>
                    </div>
                    <h3 className="mb-2 font-semibold">{risk.clause}</h3>
                    <p className="leading-relaxed">{risk.risk}</p>
                  </div>
                ))}
              </div>
            ) : (
              <div className="glass-panel p-6">
                <p className="text-ink-secondary">No specific risks identified in this document.</p>
              </div>
            )}
          </div>
        )}

        {activeTab === "clauses" && (
          <div className="space-y-6">
            <div className="flex items-center justify-between">
              <h2 className="font-display text-xl text-ink">Clause Breakdown</h2>
              <div className="text-sm text-ink-secondary">
                {report.clause_breakdown?.length || 0} section{(report.clause_breakdown?.length || 0) !== 1 ? "s" : ""}
              </div>
            </div>

            {report.clause_breakdown?.length ? (
              <div className="space-y-6">
                {report.clause_breakdown.map((clause, i) => (
                  <div key={i} className="glass-panel p-6">
                    <div className="mb-3 flex items-center justify-between">
                      <h3 className="font-semibold text-ink">{clause.title}</h3>
                      {clause.page && (
                        <span className="text-sm text-ink-muted">Page {clause.page}</span>
                      )}
                    </div>
                    <p className="leading-relaxed text-ink-secondary">{clause.summary}</p>
                  </div>
                ))}
              </div>
            ) : (
              <div className="glass-panel p-6">
                <p className="text-ink-secondary">No clause breakdown available.</p>
              </div>
            )}
          </div>
        )}

        {activeTab === "recommendations" && (
          <div className="space-y-8">
            <section>
              <h2 className="font-display text-xl text-ink">Recommendations</h2>
              {report.recommendations?.length ? (
                <ul className="glass-panel mt-4 space-y-3 p-6">
                  {report.recommendations.map((rec, i) => (
                    <li key={i} className="flex items-start gap-3">
                      <span className="mt-1 flex h-2 w-2 shrink-0 rounded-full bg-brand"></span>
                      <span className="leading-relaxed text-ink-secondary">{rec}</span>
                    </li>
                  ))}
                </ul>
              ) : (
                <div className="glass-panel mt-4 p-6">
                  <p className="text-ink-secondary">No specific recommendations provided.</p>
                </div>
              )}
            </section>

            {report.missing_provisions?.length ? (
              <section>
                <h3 className="font-display text-lg text-ink">Missing Provisions</h3>
                <ul className="glass-panel mt-4 space-y-3 p-6">
                  {report.missing_provisions.map((provision, i) => (
                    <li key={i} className="flex items-start gap-3">
                      <span className="mt-1 flex h-2 w-2 shrink-0 rounded-full bg-amber-500"></span>
                      <span className="leading-relaxed text-ink-secondary">{provision}</span>
                    </li>
                  ))}
                </ul>
              </section>
            ) : null}
          </div>
        )}

        {activeTab === "questions" && (
          <div className="space-y-6">
            <div className="flex items-center justify-between">
              <h2 className="font-display text-xl text-ink">Suggested Questions</h2>
              <div className="text-sm text-ink-secondary">
                Questions to ask your lawyer or advisor
              </div>
            </div>

            {report.suggested_questions?.length ? (
              <div className="space-y-4">
                {report.suggested_questions.map((question, i) => (
                  <div key={i} className="glass-panel p-6">
                    <div className="flex items-start gap-4">
                      <span className="mt-1 flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-brand/10 text-xs font-semibold text-brand">
                        {i + 1}
                      </span>
                      <p className="leading-relaxed text-ink-secondary">{question}</p>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="glass-panel p-6">
                <p className="text-ink-secondary">No suggested questions available.</p>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Footer */}
      <div className="mt-12 flex items-center justify-between border-t border-paper-soft pt-6">
        <Link href="/vault" className="text-brand underline">
          ← Back to Vault
        </Link>
        <p className="text-xs text-ink-muted">
          Generated on {new Date().toLocaleDateString()}
        </p>
      </div>
    </main>
  );
}