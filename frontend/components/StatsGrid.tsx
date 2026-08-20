"use client";

import { AnalyzeResponse } from "@/lib/types";


export default function StatsGrid({ result }: { result: AnalyzeResponse }) {
  const cells: { value: number; label: string; warn?: boolean }[] = [];

  if (result.stats) {
    cells.push({ value: result.stats.total_files, label: "arquivos" });
  }

  if (result.navigation) {
    cells.push({ value: result.navigation.screens_found.length, label: "telas detectadas" });
    const orphanCount = result.navigation.possibly_orphan.length;
    cells.push({ value: orphanCount, label: "possíveis órfãs", warn: orphanCount > 0 });
  }

  if (result.security) {
    const highRisk = result.security.counts["alta"] || 0;
    cells.push({ value: result.security.findings.length, label: "achados de segurança", warn: highRisk > 0 });
  }

  if (cells.length === 0) return null;

  return (
    <div className="stats-grid">
      {cells.map((cell, index) => (
        <div key={index} className={`stat-cell ${cell.warn ? "warn" : ""}`}>
          <span className="value">{cell.value}</span>
          <span className="label">{cell.label}</span>
        </div>
      ))}
    </div>
  );
}
