"use client";

import { SecuritySummary } from "@/lib/types";


export default function SecurityFindings({ security }: { security: SecuritySummary }) {
  return (
    <div>
      <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 18, flexWrap: "wrap" }}>
        <span className={`risk-badge ${security.risk_level === "nenhum achado" ? "nenhum" : security.risk_level === "alto" ? "alta" : security.risk_level === "médio" ? "média" : "baixa"}`}>
          Risco {security.risk_level}
        </span>
        <span style={{ fontFamily: "var(--font-mono)", fontSize: 12.5, color: "var(--paper-dim)" }}>
          {security.files_scanned} arquivo(s) de texto analisados
          {security.truncated ? " (varredura truncada por limite de tamanho)" : ""}
        </span>
      </div>

      {security.findings.length === 0 ? (
        <p className="empty-note">Nenhum padrão de risco conhecido foi encontrado pelo scanner determinístico.</p>
      ) : (
        security.findings.map((f, i) => (
          <div key={i} className={`finding ${f.severity}`}>
            <div className="finding-head">
              <span className={`risk-badge ${f.severity}`}>{f.severity}</span>
              <span>{f.category}</span>
              <span className="finding-file">
                {f.file}
                {f.line ? `:${f.line}` : ""}
              </span>
            </div>
            <div className="finding-desc">{f.description}</div>
          </div>
        ))
      )}
    </div>
  );
}
