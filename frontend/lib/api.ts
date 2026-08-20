import type { AnalyzeResponse, ApiErrorPayload, HealthResponse } from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000/api";

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

async function parseErrorMessage(res: Response, fallback: string): Promise<string> {
  try {
    const payload = (await res.json()) as ApiErrorPayload;
    return payload.detail || fallback;
  } catch {
    return fallback;
  }
}

export async function checkHealth(): Promise<HealthResponse> {
  const res = await fetch(`${API_BASE}/health`, { cache: "no-store" });
  if (!res.ok) {
    throw new ApiError("Não foi possível consultar o status do backend.", res.status);
  }
  return res.json();
}

export async function analyzeProject(projectPath: string, agents: string[]): Promise<AnalyzeResponse> {
  const res = await fetch(`${API_BASE}/analyze`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ project_path: projectPath, agents }),
  });

  if (!res.ok) {
    const message = await parseErrorMessage(
      res,
      "Erro ao analisar o projeto. Verifique se o backend está rodando."
    );
    throw new ApiError(message, res.status);
  }

  return res.json();
}
