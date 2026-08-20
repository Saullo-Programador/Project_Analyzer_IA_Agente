"""
Analisador de navegação — versão MVP.

Não faz parsing de AST. Usa duas heurísticas simples e baratas:

1. Detecta prováveis "telas" pelo nome do arquivo
   (Screen, Activity, Fragment, Page, View, Widget de página).
2. Para cada tela detectada, procura o nome da classe/arquivo
   referenciado em outros arquivos do projeto. Se não encontrar
   nenhuma referência fora do próprio arquivo, marca como
   "possível tela órfã".

É deliberadamente simples (compatível com "modelo básico" rodando
em hardware modesto) — o objetivo é dar sinal, não certeza.
"""
from __future__ import annotations

import re
from pathlib import Path

from app.scanners.project_scanner import ScanResult

SCREEN_NAME_PATTERN = re.compile(
    r"(Screen|Activity|Fragment|Page)\.(kt|java|dart|tsx|jsx)$"
)
SCREEN_CODE_EXTENSIONS = {".kt", ".java", ".dart", ".tsx", ".jsx"}

MAX_FILES_TO_READ_FOR_XREF = 800


def analyze_navigation(scan: ScanResult) -> dict:
    screen_files = [
        f for f in scan.files
        if SCREEN_NAME_PATTERN.search(Path(f.relative_path).name)
    ]

    if not screen_files:
        return {"screens_found": [], "possibly_orphan": [], "note": "Nenhuma tela detectada pelo padrão de nome usado (Screen/Activity/Fragment/Page)."}

    screen_class_names = [Path(f.relative_path).stem for f in screen_files]

    # monta um "blob" com o conteúdo de todos os arquivos de código
    # (limitado) pra fazer a checagem de referência cruzada
    combined_code = []
    root = Path(scan.root_path)
    for f in scan.files[:MAX_FILES_TO_READ_FOR_XREF]:
        if f.extension not in SCREEN_CODE_EXTENSIONS:
            continue
        try:
            content = (root / f.relative_path).read_text(encoding="utf-8", errors="ignore")
            combined_code.append((f.relative_path, content))
        except OSError:
            continue

    possibly_orphan = []
    for screen_file, class_name in zip(screen_files, screen_class_names):
        references_elsewhere = 0
        for rel_path, content in combined_code:
            if rel_path == screen_file.relative_path:
                continue
            if class_name in content:
                references_elsewhere += 1
        if references_elsewhere == 0:
            possibly_orphan.append(screen_file.relative_path)

    return {
        "screens_found": [f.relative_path for f in screen_files],
        "possibly_orphan": possibly_orphan,
    }
