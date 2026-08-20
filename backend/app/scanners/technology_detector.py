"""
Detector de tecnologias.

Heurística simples baseada em extensões de arquivo e presença de
arquivos de configuração conhecidos. Não depende de LLM — é
determinístico, para servir de "chão de fábrica" confiável antes
de qualquer análise generativa.
"""
from __future__ import annotations

from app.scanners.project_scanner import ScanResult

# extensão -> tecnologia
EXTENSION_HINTS = {
    ".kt": "Kotlin",
    ".java": "Java",
    ".dart": "Dart",
    ".swift": "Swift",
    ".py": "Python",
    ".ts": "TypeScript",
    ".tsx": "TypeScript / React",
    ".js": "JavaScript",
    ".jsx": "JavaScript / React",
    ".go": "Go",
    ".rb": "Ruby",
    ".php": "PHP",
    ".cs": "C#",
}

# palavra encontrada em algum arquivo de config -> tecnologia/framework
DEPENDENCY_HINTS = {
    "flutter": "Flutter",
    "jetpack.compose": "Jetpack Compose",
    "androidx.compose": "Jetpack Compose",
    "retrofit": "Retrofit",
    "okhttp": "OkHttp",
    "hilt": "Hilt",
    "dagger": "Dagger",
    "firebase": "Firebase",
    "room": "Room",
    "kotlinx.coroutines": "Coroutines",
    "riverpod": "Riverpod",
    "flutter_bloc": "Bloc",
    "get:": "GetX",
    "dio:": "Dio",
    "go_router": "GoRouter",
    "provider:": "Provider",
    "fastapi": "FastAPI",
    "flask": "Flask",
    "django": "Django",
    "spring-boot": "Spring Boot",
    "express": "Express",
    "@nestjs": "NestJS",
    "next": "Next.js",
    "react": "React",
    "@angular/core": "Angular",
}


def detect_technologies(scan: ScanResult) -> dict:
    languages = set()
    for ext, count in scan.extension_counts.items():
        if ext in EXTENSION_HINTS and count > 0:
            languages.add(EXTENSION_HINTS[ext])

    frameworks = set()
    config_blob = "\n".join(scan.config_file_contents.values()).lower()
    for keyword, tech in DEPENDENCY_HINTS.items():
        if keyword in config_blob:
            frameworks.add(tech)

    platform = _guess_platform(scan, languages, frameworks)

    return {
        "languages": sorted(languages),
        "frameworks": sorted(frameworks),
        "platform": platform,
        "config_files_found": sorted(scan.config_file_contents.keys()),
    }


def _guess_platform(scan: ScanResult, languages: set[str], frameworks: set[str]) -> str:
    if "pubspec.yaml" in scan.config_file_contents or "Flutter" in frameworks:
        return "Flutter (mobile multiplataforma)"
    if "AndroidManifest.xml" in scan.config_file_contents:
        return "Android nativo"
    if "package.json" in scan.config_file_contents:
        if "Angular" in frameworks:
            return "Web (Angular)"
        if "Next.js" in frameworks or "React" in frameworks:
            return "Web (React/Next.js)"
        return "Node.js / Web"
    if "pom.xml" in scan.config_file_contents or "Spring Boot" in frameworks:
        return "Backend Java (Spring)"
    if "requirements.txt" in scan.config_file_contents or "pyproject.toml" in scan.config_file_contents:
        return "Backend Python"
    if "Swift" in languages:
        return "iOS nativo"
    return "Não identificado com certeza"
