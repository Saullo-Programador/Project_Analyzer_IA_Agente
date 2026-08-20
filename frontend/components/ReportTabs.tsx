"use client";

import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import SecurityFindings from "./SecurityFindings";
import { AnalyzeResponse } from "@/lib/types";

type TabId = "report" | "security";

export default function ReportTabs({ result }: { result: AnalyzeResponse }) {
  const hasSecurity = !!result.security;
  const [tab, setTab] = useState<TabId>("report");
  const findingsCount = result.security?.findings.length ?? 0;

  return (
    <div>
      {hasSecurity && (
        <div className="tabs">
          <button className={`tab ${tab === "report" ? "active" : ""}`} onClick={() => setTab("report")}>
            Relatório
          </button>
          <button className={`tab ${tab === "security" ? "active" : ""}`} onClick={() => setTab("security")}>
            Segurança <span className="count">({findingsCount})</span>
          </button>
        </div>
      )}


      {!hasSecurity || tab === "report" ? (
        <article className="markdown-body" style={{ marginTop: 24 }}>
          <ReactMarkdown remarkPlugins={[remarkGfm]}>{result.report_markdown}</ReactMarkdown>
        </article>
      ) : (
        <div style={{ marginTop: 24 }}>
          <article className="markdown-body" style={{ marginBottom: 24 }}>
            <ReactMarkdown remarkPlugins={[remarkGfm]}>{result.security.report_markdown}</ReactMarkdown>
          </article>
          <div className="section-heading">Achados brutos do scanner</div>
          <SecurityFindings security={result.security} />
        </div>
      )}
    </div>
  );
}
