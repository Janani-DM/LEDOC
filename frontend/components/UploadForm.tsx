"use client";

import { useAuth } from "@clerk/nextjs";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { apiUrl, authorizedFetch } from "@/lib/api";

type DocumentStatus = "processing" | "completed" | "failed";

type DocumentItem = {
  id: string;
  filename: string;
  status: DocumentStatus;
  risk_score?: number;
  report_id?: string;
};

export function UploadForm() {
  const { getToken, isLoaded, isSignedIn } = useAuth();
  const router = useRouter();
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [uploadedDocId, setUploadedDocId] = useState<string | null>(null);
  const [pollingStatus, setPollingStatus] = useState<DocumentStatus | null>(null);

  // Polling effect for document processing
  useEffect(() => {
    if (!uploadedDocId || !isSignedIn || pollingStatus === "completed" || pollingStatus === "failed") {
      return;
    }

    const pollDocument = async () => {
      try {
        const token = await getToken();
        const res = await authorizedFetch(token, "/documents");
        if (!res.ok) return;
        
        const data = await res.json();
        const documents: DocumentItem[] = data.documents || [];
        const doc = documents.find(d => d.id === uploadedDocId);
        
        if (doc) {
          setPollingStatus(doc.status);
          
          if (doc.status === "completed" && doc.report_id) {
            setMessage("✅ Processing complete! Redirecting to report...");
            // Auto-navigate to report after a brief delay
            setTimeout(() => {
              router.push(`/report/${doc.report_id}`);
            }, 1500);
          } else if (doc.status === "failed") {
            setError("❌ Document processing failed. Please try uploading again.");
            setUploadedDocId(null);
          }
        }
      } catch (err) {
        console.error("Polling error:", err);
      }
    };

    // Initial poll, then every 3 seconds
    pollDocument();
    const interval = setInterval(pollDocument, 3000);

    return () => clearInterval(interval);
  }, [uploadedDocId, isSignedIn, getToken, router, pollingStatus]);

  async function onSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setMessage(null);
    setError(null);
    setUploadedDocId(null);
    setPollingStatus(null);
    
    if (!isSignedIn) {
      setError("Sign in to upload.");
      return;
    }
    
    const form = e.currentTarget;
    const fdIn = new FormData(form);
    const file = fdIn.get("file");
    
    if (!(file instanceof File) || file.size === 0) {
      setError("Choose a PDF or DOCX file.");
      return;
    }
    
    setBusy(true);
    try {
      const token = await getToken();
      const body = new FormData();
      body.append("file", file);
      body.append("document_type", (fdIn.get("document_type") as string) || "generic");
      
      const res = await fetch(apiUrl("/upload"), {
        method: "POST",
        headers: token ? { Authorization: `Bearer ${token}` } : {},
        body,
      });
      
      const responseText = await res.text();
      if (!res.ok) throw new Error(responseText || `Upload failed (${res.status})`);
      
      const result = JSON.parse(responseText);
      
      if (result.document_id && result.status === "processing") {
        setMessage("📄 Upload successful! Processing document...");
        setUploadedDocId(result.document_id);
        setPollingStatus("processing");
        form.reset();
      } else {
        throw new Error("Unexpected response format from server");
      }
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setBusy(false);
    }
  }

  if (!isLoaded) {
    return <p className="text-ink-secondary">Loading…</p>;
  }

  if (!isSignedIn) {
    return (
      <p className="mt-6 rounded-xl border border-brand/15 bg-paper-surface p-6 text-ink-secondary">
        Please <Link href="/auth/sign-in" className="font-medium text-brand underline">sign in</Link>{" "}
        to upload documents.
      </p>
    );
  }

  const getStatusDisplay = () => {
    if (!pollingStatus) return null;
    
    switch (pollingStatus) {
      case "processing":
        return (
          <div className="flex items-center gap-3 rounded-xl border border-blue-200 bg-blue-50 p-4 text-blue-900">
            <div className="animate-spin h-4 w-4 border-2 border-blue-600 border-t-transparent rounded-full"></div>
            <span>Analyzing document... This may take a few moments.</span>
          </div>
        );
      case "completed":
        return (
          <div className="rounded-xl border border-green-200 bg-green-50 p-4 text-green-900">
            ✅ Analysis complete! Redirecting to your report...
          </div>
        );
      case "failed":
        return (
          <div className="rounded-xl border border-red-200 bg-red-50 p-4 text-red-900">
            ❌ Processing failed. Please try again.
          </div>
        );
      default:
        return null;
    }
  };

  return (
    <div className="mt-8 space-y-6">
      <form onSubmit={onSubmit} className="glass-panel space-y-6 p-8">
        <div>
          <label htmlFor="doc-type" className="block text-sm font-medium text-ink">
            Document type
          </label>
          <select
            id="doc-type"
            name="document_type"
            className="mt-2 w-full rounded-xl border border-brand/15 bg-white px-4 py-2.5 text-sm text-ink"
            defaultValue="generic"
            disabled={busy || pollingStatus === "processing"}
          >
            <option value="generic">Generic</option>
            <option value="lease">Lease</option>
            <option value="nda">NDA</option>
            <option value="clinical">Clinical packet</option>
          </select>
        </div>
        <div>
          <label htmlFor="file" className="block text-sm font-medium text-ink">
            File (PDF or DOCX)
          </label>
          <input
            id="file"
            name="file"
            type="file"
            accept=".pdf,.doc,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            required
            disabled={busy || pollingStatus === "processing"}
            className="mt-2 block w-full text-sm text-ink file:mr-4 file:rounded-lg file:border-0 file:bg-brand file:px-4 file:py-2 file:text-sm file:font-semibold file:text-paper disabled:opacity-50"
          />
        </div>
        <button
          type="submit"
          disabled={busy || pollingStatus === "processing"}
          className="w-full rounded-xl bg-ink py-3 text-sm font-semibold text-paper hover:bg-brand disabled:opacity-60"
        >
          {busy ? "Uploading…" : pollingStatus === "processing" ? "Processing…" : "Upload & analyze"}
        </button>
        
        {/* Status Messages */}
        {getStatusDisplay()}
        {message && !pollingStatus && <p className="text-sm text-green-800">{message}</p>}
        {error && <p className="text-sm text-red-800">{error}</p>}
      </form>

      {pollingStatus === "processing" && (
        <div className="glass-panel p-6 text-center">
          <h3 className="font-semibold text-ink mb-2">What's happening?</h3>
          <ul className="text-sm text-ink-secondary space-y-1">
            <li>🔍 Extracting text from your document</li>
            <li>🧠 Running AI analysis for risks and clauses</li>
            <li>📊 Generating risk scores and recommendations</li>
            <li>📄 Creating your executive report</li>
          </ul>
          <p className="mt-4 text-xs text-ink-muted">
            Processing typically takes 30-60 seconds depending on document size.
          </p>
        </div>
      )}
    </div>
  );
}