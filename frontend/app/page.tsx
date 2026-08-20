"use client";

import AnalyzeForm from "@/components/AnalyzeForm";
import ReportTabs from "@/components/ReportTabs";
import StatsGrid from "@/components/StatsGrid";
import StatusBar from "@/components/StatusBar";
import { analyzeProject, checkHealth } from "@/lib/api";
import { AnalyzeResponse } from "@/lib/types";
import { useEffect, useState } from "react";

export default function Home() {
  const [projectPath, setProjectPath] = useState("");
  const [selectedAgents, setSelectedAgents] = useState<string[]>([
    "project_analyzer",
    "security_analyzer",
  ]);

  const [loading, setLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState("");
  const [result, setResult] = useState<AnalyzeResponse | null>(null);

  const [ollamaAvailable, setOllamaAvailable] = useState<boolean | null>(null);
  const [ollamaModel, setOllamaModel] = useState("");

  useEffect(() => {
    checkHealth()
      .then((h) => {
        setOllamaAvailable(h.ollama_available);
        setOllamaModel(h.ollama_model);
      })
      .catch(() => setOllamaAvailable(false));
  }, []);

  function toggleAgent(agent: string) {
    setSelectedAgents((current) =>
      current.includes(agent)
        ? current.filter((item) => item !== agent)
        : [...current, agent]
    );
  }

  async function runAnalysis() {
    if (!projectPath.trim() || selectedAgents.length === 0) return;

    setLoading(true);
    setErrorMessage("");
    setResult(null);

    try {
      const res = await analyzeProject(
        projectPath.trim(),
        selectedAgents
      );

      setResult(res);
    } catch (err) {
      const message =
        err instanceof Error
          ? err.message
          : "Erro ao analisar o projeto. Verifique se o backend está rodando.";

      setErrorMessage(message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="shell">
      <div className="eyebrow">Diagnóstico local de código</div>

      <h1 className="title">AI Project Analyzer</h1>

      <p className="subtitle">
        Análise estrutural e de segurança de projetos de software, rodando
        100% local via Ollama.
      </p>

      <StatusBar
        ollamaAvailable={ollamaAvailable}
        ollamaModel={ollamaModel}
      />

      <AnalyzeForm
        projectPath={projectPath}
        selectedAgents={selectedAgents}
        loading={loading}
        onPathChange={setProjectPath}
        onToggleAgent={toggleAgent}
        onSubmit={runAnalysis}
      />

      {errorMessage && (
        <p className="error-banner">
          {errorMessage}
        </p>
      )}

      {result && (
        <section style={{ marginTop: 8 }}>
          <StatsGrid result={result} />

          <p className="report-file">
            Relatório salvo em: <code>{result.report_file}</code>
          </p>

          <div className="section-heading">
            Resultado da análise
          </div>

          <ReportTabs result={result} />
        </section>
      )}

      <footer className="foot-note">
        ai-project-analyzer · frontend Next.js
      </footer>
    </main>
  );
}