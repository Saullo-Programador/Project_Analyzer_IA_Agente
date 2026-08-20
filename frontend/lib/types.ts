export interface Stats {
  total_files: number;
  extension_counts: Record<string, number>;
  truncated: boolean;
}

export interface Technologies {
  languages: string[];
  frameworks: string[];
  platform: string;
  config_files_found: string[];
}

export interface Navigation {
  screens_found: string[];
  possibly_orphan: string[];
}

export type Severity = "alta" | "média" | "baixa";

export interface SecurityFinding {
  severity: Severity;
  category: string;
  file: string;
  line: number | null;
  description: string;
}

export interface SecuritySummary {
  risk_level: string;
  counts: Record<string, number>;
  files_scanned: number;
  truncated: boolean;
  findings: SecurityFinding[];
  report_markdown: string;
}

export interface AnalyzeResponse {
  project_name: string;
  root_path: string;
  generated_at: string;
  stats: Stats;
  technologies: Technologies;
  navigation: Navigation;
  security: SecuritySummary;
  report_markdown: string;
  report_file: string;
}

export interface HealthResponse {
  ollama_available: boolean;
  ollama_host: string;
  ollama_model: string;
}

export interface ApiErrorPayload {
  detail?: string;
}

export interface AgentOption {
  id: string;
  label: string;
  description: string;
}

export const AVAILABLE_AGENTS: AgentOption[] = [
  {
    id: "project_analysis",
    label: "Analista de Projeto",
    description: "Estrutura, tecnologias e navegação entre telas"
  },
  {
    id: "security_analysis",
    label: "Analista de Segurança",
    description: "Análise de vulnerabilidades e riscos de segurança"
  }
];