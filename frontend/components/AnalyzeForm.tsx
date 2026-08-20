"use client";

import { AVAILABLE_AGENTS } from "../lib/types";

interface Props {
  projectPath: string;
  selectedAgents: string[];
  loading: boolean;
  onPathChange: (value: string) => void;
  onToggleAgent: (agent: string) => void;
  onSubmit: () => void;
}

export default function AnalyzeForm({ 
  projectPath, 
  selectedAgents, 
  loading, 
  onPathChange, 
  onToggleAgent, 
  onSubmit 
}: Props) {
  const pathFilled = projectPath.trim().length > 0;
  const canSubmit = pathFilled && selectedAgents.length > 0 && !loading;
  return (
    <section className={`panel ${loading ? "scan-frame" : ""}`}>
      <label className="field-label" htmlFor="projectPath">
        Caminho do projeto
      </label>
      <div className="path-row">
        <input
          id="projectPath"
          className="path-input"
          type="text"
          placeholder="C:\Users\Saullo\AndroidStudioProjects\App_ElaMais"
          value={projectPath}
          onChange={(e) => onPathChange(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter") onSubmit();
          }}
        />
        <button className="btn" onClick={onSubmit} disabled={!canSubmit}>
          {loading ? "Analisando..." : "Analisar projeto"}
        </button>
      </div>
      {pathFilled && (
        <div className="agents-picker">
          <span className="field-label" style={{marginBottom: 10}}>Agentes de rodar (em sequência)</span>
          <label className="field-label">Selecione os agentes de análise:</label>
          <div className="agents-chips">
            {AVAILABLE_AGENTS.map((agent) => {
              const active = selectedAgents.includes(agent.id);
              return (
                <button
                  key={agent.id}
                  type="button"
                  className={`agent-chip ${active ? "active" : ""}`}
                  onClick={() => onToggleAgent(agent.id)}
                  disabled={loading}
                  aria-pressed={active}
                >
                  <span className="agent-chip-check">{active ? "✓" : ""}</span>
                  <span>
                    <span className="agent-chip-label">{agent.label}</span>
                    <span className="agent-chip-desc">{agent.description}</span>
                  </span>
                </button>
              );
            })}
          </div>
          {selectedAgents.length === 0 && (
            <p className="no-agents-selected">Nenhum agente selecionado.</p>
          )}
        </div>
      )}
    </section>
  );
}
