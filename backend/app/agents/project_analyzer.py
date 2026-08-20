"""
Agente Analista de Projeto (MVP - Etapa 1 do documento original):

  Selecionar pasta -> Scanner -> Identificar tecnologia ->
  Mapear estrutura -> Analisar com LLM -> Gerar PROJECT_ANALYSIS.md

Importante: o projeto INTEIRO nunca é enviado à LLM. Só um resumo
condensado (estrutura + tecnologias + trechos de config + achados
determinísticos de navegação). Isso é o que permite rodar com
modelo pequeno/quantizado em hardware modesto.
"""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass

from app.scanners.navigation_analyzer import analyze_navigation
from app.scanners.project_scanner import ScanResult, scan_project
from app.scanners.technology_detector import detect_technologies
from app.services.ollama_client import generate

MAX_FILES_IN_PROMPT = 150


@dataclass
class AnalysisResult:
    project_name: str
    root_path: str
    generated_at: str
    stats: dict
    technologies: dict
    navigation: dict
    llm_summary: str
    report_markdown: str


def _build_structure_preview(scan: ScanResult) -> str:
    """Lista só uma amostra de caminhos — o bastante pra dar contexto
    sem estourar a janela de contexto do modelo local."""
    paths = [f.relative_path for f in scan.files[:MAX_FILES_IN_PROMPT]]
    preview = "\n".join(f"- {p}" for p in paths)
    if scan.total_files > len(paths):
        preview += f"\n- ... e mais {scan.total_files - len(paths)} arquivo(s) não listados aqui"
    return preview


def _build_prompt(scan: ScanResult, tech: dict, nav: dict) -> str:
    config_excerpt = "\n\n".join(
        f"### {name}\n```\n{content[:1200]}\n```"
        for name, content in scan.config_file_contents.items()
    ) or "(nenhum arquivo de configuração relevante encontrado)"

    orphan_lines = "\n".join(f"- {p}" for p in nav.get("possibly_orphan", [])) or "(nenhuma)"

    return f"""Você é um engenheiro de software sênior fazendo a análise inicial de um projeto que você nunca viu antes, para um desenvolvedor que acabou de recebê-lo.

Abaixo estão EVIDÊNCIAS coletadas por ferramentas determinísticas (não invente nada além disso; se faltar informação, diga que não foi possível determinar).

## Projeto
Nome: {scan.project_name}
Total de arquivos (após filtro): {scan.total_files}

## Tecnologias detectadas (determinístico)
Linguagens: {', '.join(tech['languages']) or 'não identificado'}
Frameworks/bibliotecas: {', '.join(tech['frameworks']) or 'não identificado'}
Plataforma provável: {tech['platform']}

## Arquivos de configuração encontrados
{config_excerpt}

## Amostra da estrutura de arquivos
{_build_structure_preview(scan)}

## Telas detectadas por heurística de nome
{', '.join(nav.get('screens_found', [])) or '(nenhuma tela detectada pelo padrão de nome usado)'}

## Possíveis telas órfãs (sem nenhuma referência encontrada em outros arquivos)
{orphan_lines}

---

Com base SOMENTE nessas evidências, escreva uma análise em Markdown com estas seções:

## Visão geral
(2-3 frases sobre o que parece ser esse projeto)

## Arquitetura provável
(baseado nos padrões de pastas/nomes de arquivo visíveis na amostra: MVC, MVVM, Clean Architecture, etc. Diga se não houver evidência suficiente)

## Observações sobre navegação
(comente as telas órfãs listadas, se houver, sugerindo que sejam verificadas manualmente)

## Possíveis problemas
(liste só problemas que têm evidência nos dados acima — não invente)

## Recomendações
(3 a 5 recomendações práticas e específicas para esse projeto)

Seja direto e conciso. Não repita os dados brutos que já foram listados acima."""


async def run_analysis(root_path: str) -> AnalysisResult:
    scan = scan_project(root_path)
    tech = detect_technologies(scan)
    nav = analyze_navigation(scan)

    prompt = _build_prompt(scan, tech, nav)
    llm_summary = await generate(prompt)

    generated_at = dt.datetime.now().strftime("%Y-%m-%d %H:%M")

    stats = {
        "total_files": scan.total_files,
        "extension_counts": scan.extension_counts,
        "truncated": scan.truncated,
    }

    report_markdown = f"""# Análise do projeto: {scan.project_name}

Gerado em {generated_at}
Caminho: `{scan.root_path}`

## Tecnologias
- Linguagens: {', '.join(tech['languages']) or 'não identificado'}
- Frameworks/bibliotecas: {', '.join(tech['frameworks']) or 'não identificado'}
- Plataforma provável: {tech['platform']}

## Estatísticas
- Total de arquivos analisados: {scan.total_files}
- Telas detectadas: {len(nav.get('screens_found', []))}
- Possíveis telas órfãs: {len(nav.get('possibly_orphan', []))}

{llm_summary}
"""

    return AnalysisResult(
        project_name=scan.project_name,
        root_path=scan.root_path,
        generated_at=generated_at,
        stats=stats,
        technologies=tech,
        navigation=nav,
        llm_summary=llm_summary,
        report_markdown=report_markdown,
    )
