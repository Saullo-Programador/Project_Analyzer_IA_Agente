from __future__ import annotations

import datetime as dt
import os
import re
from pathlib import Path

from fastapi import FastAPI, HTTPException  # type: ignore
from fastapi.middleware.cors import CORSMiddleware  # type: ignore

from app.agents.project_analyzer import run_analysis
from app.agents.security_agent import run_security_analysis
from app.models.schemas import AnalyzeRequest, AnalyzeResponse, HealthResponse
from app.services.ollama_client import OLLAMA_HOST, OLLAMA_MODEL, OllamaError, is_ollama_available

app = FastAPI(title="AI Software Project Analyzer", version="0.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

REPORTS_DIR = Path(os.environ.get("REPORTS_DIR", Path(__file__).resolve().parents[2] / "reports"))
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

AGENT_REGISTRY: dict[str, callable] = {
    "project_analyzer": run_analysis,
    "security_analyzer": run_security_analysis
}


@app.get("/api/health", response_model=HealthResponse)
async def health():
    return HealthResponse(
        ollama_available=await is_ollama_available(),
        ollama_host=OLLAMA_HOST,
        ollama_model=OLLAMA_MODEL,
    )


@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze(req: AnalyzeRequest):
    """
    Roda os dois agentes de forma independente e em paralelo:

    - Agente Analista de Projeto (app.agents.project_analyzer) — estrutura,
      tecnologias, navegação.
    - Agente de Segurança (app.agents.security_agent) — segredos expostos,
      configurações inseguras, funções perigosas.

    Nenhum dos dois depende do outro internamente; é aqui na rota que os
    dois resultados são combinados em um único relatório e uma única
    resposta pro frontend.
    """

    project_dir = Path(req.project_path)
    if not project_dir.exists():
        raise HTTPException(status_code=404, detail="Diretório do projeto não encontrado: {req.project_path}")
    selected_agents = [a for a in req.agents if a in AGENT_REGISTRY]
    if not selected_agents:
        raise HTTPException(
            status_code=400, 
            detail=f"Nenhum agente válido selecionado. Opções disponíveis: {','.join(AGENT_REGISTRY)}",
        )

    analysis_results = None
    security_results = None

    try:
        if "project_analyzer" in selected_agents:
            analysis_result = await run_analysis(req.project_path)
        if "security_analyzer" in selected_agents:
            project_name = analysis_result.project_name if analysis_result else Path(req.project_path).name
            security_result = await run_security_analysis(project_name, req.project_path)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except OllamaError as exc:
        raise HTTPException(status_code=503, detail=str(exc))

    project_name = analysis_result.project_name if analysis_result else Path(req.project_path).name
    root_path = analysis_result.root_path if analysis_result else str(project_dir.resolve())
    generated_at = analysis_result.generated_at if analysis_result else dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    report_parts = []
    if analysis_result:
        report_parts.append(analysis_result.report_markdown)
    if security_result:
        report_parts.append(security_result['report_markdown'])
        report_parts.append(f"### Achados brutos de segurança ({len(security_result['findings'])})")
        report_parts.append(_format_findings_table(security_result['findings']))

    combined_markdown = f"""{analysis_result.report_markdown}

---

{security_result['report_markdown']}

### Achados brutos de segurança ({len(security_result['findings'])})
{_format_findings_table(security_result['findings'])}
"""

    safe_name = re.sub(r"[^a-zA-Z0-9_-]+", "_", analysis_result.project_name) or "projeto"
    report_file = REPORTS_DIR / f"{safe_name}_{analysis_result.generated_at.replace(':', '-').replace(' ', '_')}.md"
    report_file.write_text(combined_markdown, encoding="utf-8")

    return AnalyzeResponse(
        project_name=analysis_result.project_name,
        root_path=analysis_result.root_path,
        generated_at=analysis_result.generated_at,
        stats=analysis_result.stats,
        technologies=analysis_result.technologies,
        navigation=analysis_result.navigation,
        security=security_result,
        report_markdown=combined_markdown,
        report_file=str(report_file),
    )


def _format_findings_table(findings: list[dict], max_rows: int = 100) -> str:
    if not findings:
        return "(nenhum achado)"

    rows = findings[:max_rows]
    header = "| Severidade | Categoria | Arquivo | Descrição |\n|---|---|---|---|"
    body = "\n".join(
        f"| {f['severity']} | {f['category']} | "
        f"{f['file']}{':' + str(f['line']) if f.get('line') else ''} | {f['description']} |"
        for f in rows
    )
    table = f"{header}\n{body}"

    omitted = len(findings) - len(rows)
    if omitted > 0:
        table += f"\n\n_... e mais {omitted} achado(s) não exibidos nesta tabela._"
    return table