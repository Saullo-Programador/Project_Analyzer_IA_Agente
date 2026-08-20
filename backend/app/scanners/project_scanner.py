"""
Scanner de projeto.

Percorre o diretório informado, ignora pastas/arquivos irrelevantes
e monta uma estrutura leve (sem carregar conteúdo de tudo) para
ser usada pelos outros agentes.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

IGNORED_DIRS = {
    ".git", ".gradle", ".idea", ".vscode", "build", "node_modules",
    "dist", "target", ".dart_tool", ".next", "__pycache__", ".venv",
    "venv", "env", ".mvn", "out", "bin", "obj", ".angular",
}

IGNORED_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".gif", ".mp4", ".webp", ".ico", ".svg",
    ".ttf", ".otf", ".woff", ".woff2", ".mp3", ".wav", ".zip", ".jar",
    ".class", ".lock", ".map",
}

# Arquivos de config que valem a pena ler o conteúdo inteiro
# (dão pistas fortes sobre tecnologia/dependências)
CONFIG_FILES_OF_INTEREST = {
    "pubspec.yaml", "build.gradle", "build.gradle.kts", "settings.gradle",
    "AndroidManifest.xml", "package.json", "requirements.txt",
    "pyproject.toml", "pom.xml", "docker-compose.yml", "Dockerfile",
}

MAX_CONFIG_FILE_CHARS = 4000
MAX_FILES_LISTED = 2000


@dataclass
class ScannedFile:
    relative_path: str
    extension: str
    size_bytes: int


@dataclass
class ScanResult:
    root_path: str
    project_name: str
    files: list[ScannedFile] = field(default_factory=list)
    extension_counts: dict[str, int] = field(default_factory=dict)
    config_file_contents: dict[str, str] = field(default_factory=dict)
    total_files: int = 0
    truncated: bool = False


def scan_project(root_path: str) -> ScanResult:
    root = Path(root_path)
    if not root.exists() or not root.is_dir():
        raise FileNotFoundError(f"Caminho não encontrado ou não é uma pasta: {root_path}")

    result = ScanResult(root_path=str(root), project_name=root.name)

    for dirpath, dirnames, filenames in os.walk(root):
        # poda pastas ignoradas in-place (evita descer nelas)
        dirnames[:] = [d for d in dirnames if d not in IGNORED_DIRS and not d.startswith(".")]

        for filename in filenames:
            full_path = Path(dirpath) / filename
            ext = full_path.suffix.lower()

            if ext in IGNORED_EXTENSIONS:
                continue

            try:
                size = full_path.stat().st_size
            except OSError:
                continue

            rel_path = str(full_path.relative_to(root)).replace("\\", "/")

            result.total_files += 1
            result.extension_counts[ext] = result.extension_counts.get(ext, 0) + 1

            if len(result.files) < MAX_FILES_LISTED:
                result.files.append(ScannedFile(rel_path, ext, size))
            else:
                result.truncated = True

            if filename in CONFIG_FILES_OF_INTEREST and filename not in result.config_file_contents:
                try:
                    content = full_path.read_text(encoding="utf-8", errors="ignore")
                    result.config_file_contents[filename] = content[:MAX_CONFIG_FILE_CHARS]
                except OSError:
                    pass

    return result
