"""
Agente de Segurança.

Interpreta os achados determinísticos do scanner de segurança
(app.scanners.security_scanner) e escreve uma seção de análise em
Markdown. Assim como o Agente Analista de Projeto, a LLM nunca varre
o código-fonte diretamente — ela só recebe a lista de achados já
extraída de forma determinística. Isso mantém o mesmo princípio do
projeto original: nada é enviado à LLM além de um resumo condensado,
e nenhuma vulnerabilidade é "inventada" pelo modelo.
"""
from __future__ import annotations

from app.scanners.security_scanner import SecurityScanResult, scan_security, summarize
from app.services.ollama_client import generate

MAX_FINDINGS_IN_PROMPT = 60


def _build_prompt(project_name: str, summary: dict) -> str:
    findings = summary["findings"][:MAX_FINDINGS_IN_PROMPT]
    findings_lines = "\n".join(
        f"- [{f['severity'].upper()}] {f['category']} em `{f['file']}`"
        + (f":{f['line']}" if f["line"] else "")
        + f" — {f['description']}"
        for f in findings
    ) or "(nenhum achado pelo scanner determinístico)"

    omitted = len(summary["findings"]) - len(findings)
    if omitted > 0:
        findings_lines += f"\n- ... e mais {omitted} achado(s) não listados aqui"

    return f"""Você é um engenheiro de segurança de aplicações (AppSec) revisando os achados de um scanner estático determinístico para o projeto "{project_name}".

IMPORTANTE: você não tem acesso ao código-fonte completo, apenas aos achados listados abaixo. Não invente vulnerabilidades que não estejam na lista. Se um achado parecer provavelmente falso-positivo (ex: variável de exemplo, pasta de teste/mock), diga isso explicitamente.

## Achados do scanner (determinístico)
Nível de risco calculado: {summary['risk_level']}
Contagem por severidade: alta={summary['counts'].get('alta', 0)}, média={summary['counts'].get('média', 0)}, baixa={summary['counts'].get('baixa', 0)}
Arquivos de texto analisados: {summary['files_scanned']}

{findings_lines}

---

Com base SOMENTE nesses achados, escreva em Markdown:

## Análise de Segurança

### Resumo do risco
(1-2 frases sobre a postura de segurança geral do projeto)

### Principais riscos
(agrupe por categoria os achados de severidade alta/média mais relevantes, com uma explicação curta do impacto de cada um)

### Possíveis falsos positivos
(se algum achado parecer não crítico — ex: está em pasta de teste/exemplo — mencione aqui; senão escreva "nenhum identificado")

### Recomendações priorizadas
(lista numerada, de 3 a 6 ações concretas, da mais urgente para a menos urgente)

Seja direto e técnico. Não repita a lista de achados brutos — apenas interprete-a."""


async def run_security_analysis(project_name: str, root_path: str) -> dict:
    scan_result: SecurityScanResult = scan_security(root_path)
    summary = summarize(scan_result)

    prompt = _build_prompt(project_name, summary)
    summary["report_markdown"] = await generate(prompt)

    return summary