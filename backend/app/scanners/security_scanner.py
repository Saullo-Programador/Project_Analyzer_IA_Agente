"""
Scanner de segurança (determinístico).

Varre os arquivos de texto do projeto em busca de padrões conhecidos
de risco: segredos versionados, más práticas de configuração e uso
de funções perigosas. É 100% determinístico e roda ANTES do agente
de IA — a LLM nunca varre o código-fonte diretamente, só recebe os
achados já extraídos aqui. Isso evita que o modelo "alucine"
vulnerabilidades que não existem.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path

from app.scanners.project_scanner import IGNORED_DIRS

MAX_FILE_SIZE_BYTES = 300_000
MAX_FILES_SCANNED = 800
MAX_FINDINGS = 300

TEXT_EXTENSIONS = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".kt", ".java", ".dart", ".swift",
    ".go", ".rb", ".php", ".cs", ".json", ".yml", ".yaml", ".xml", ".env",
    ".properties", ".gradle", ".toml", ".ini", ".cfg", ".sql", ".html",
}

SEVERITY_HIGH = "alta"
SEVERITY_MEDIUM = "média"
SEVERITY_LOW = "baixa"


@dataclass
class SecurityFinding:
    severity: str
    category: str
    file: str
    line: int | None
    description: str


@dataclass
class SecurityScanResult:
    findings: list[SecurityFinding] = field(default_factory=list)
    files_scanned: int = 0
    truncated: bool = False


# (pattern, categoria, severidade, descrição)
_PATTERNS: list[tuple[re.Pattern, str, str, str]] = [
    (re.compile(r"AKIA[0-9A-Z]{16}"),
     "Credencial exposta", SEVERITY_HIGH, "Possível AWS Access Key ID hardcoded no código"),
    (re.compile(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----"),
     "Credencial exposta", SEVERITY_HIGH, "Chave privada versionada no repositório"),
    (re.compile(r"(?i)(api[_-]?key|secret[_-]?key|access[_-]?token|client[_-]?secret)\s*[:=]\s*['\"][A-Za-z0-9_\-.]{12,}['\"]"),
     "Credencial exposta", SEVERITY_HIGH, "Possível chave/segredo hardcoded no código"),
    (re.compile(r"(?i)(password|senha|pwd)\s*[:=]\s*['\"][^'\"]{3,}['\"]"),
     "Credencial exposta", SEVERITY_HIGH, "Possível senha hardcoded no código"),
    (re.compile(r"(?i)mongodb(\+srv)?://[^:\s]+:[^@\s]+@"),
     "Credencial exposta", SEVERITY_HIGH, "String de conexão com credenciais embutidas"),
    (re.compile(r"(?i)postgres(ql)?://[^:\s]+:[^@\s]+@"),
     "Credencial exposta", SEVERITY_HIGH, "String de conexão com credenciais embutidas"),
    (re.compile(r"(?i)\bDEBUG\s*=\s*True\b"),
     "Configuração insegura", SEVERITY_MEDIUM, "Modo debug ativado (pode vazar stack trace/segredos em produção)"),
    (re.compile(r"allow_origins\s*=\s*\[\s*['\"]\*['\"]\s*\]"),
     "Configuração insegura", SEVERITY_MEDIUM, "CORS liberado para qualquer origem (*)"),
    (re.compile(r"(?i)verify\s*=\s*False"),
     "Configuração insegura", SEVERITY_MEDIUM, "Verificação de certificado TLS/SSL desativada"),
    (re.compile(r"android:usesCleartextTraffic\s*=\s*\"true\""),
     "Configuração insegura", SEVERITY_MEDIUM, "Tráfego HTTP não criptografado permitido (Android)"),
    (re.compile(r"android:debuggable\s*=\s*\"true\""),
     "Configuração insegura", SEVERITY_MEDIUM, "App Android configurado como debuggable"),
    (re.compile(r"\beval\s*\("),
     "Função perigosa", SEVERITY_MEDIUM, "Uso de eval() — risco de execução de código arbitrário"),
    (re.compile(r"\bexec\s*\("),
     "Função perigosa", SEVERITY_MEDIUM, "Uso de exec() — risco de execução de código arbitrário"),
    (re.compile(r"child_process\.exec\s*\("),
     "Função perigosa", SEVERITY_MEDIUM, "Execução de shell a partir de input potencialmente não validado"),
    (re.compile(r"(?i)\bhashlib\.md5\(|\bhashlib\.sha1\("),
     "Criptografia fraca", SEVERITY_LOW, "Uso de hash fraco (MD5/SHA1) — evitar para senhas/tokens"),
    (re.compile(r'f["\'].*(SELECT|INSERT|UPDATE|DELETE).*\{'),
     "Injeção de SQL", SEVERITY_HIGH, "Possível SQL montado por concatenação/f-string (risco de SQL Injection)"),
    (re.compile(r"(?i)\.innerHTML\s*="),
     "XSS potencial", SEVERITY_LOW, "Atribuição direta a innerHTML — validar/escapar conteúdo dinâmico"),
    (re.compile(r"(?i)TODO.*(senha|password|secret|token|fix.*security|vulnerab)"),
     "Nota do desenvolvedor", SEVERITY_LOW, "Comentário TODO/FIXME menciona pendência de segurança"),
]

_SENSITIVE_FILENAMES: dict[str, tuple[str, str]] = {
    ".env": (SEVERITY_HIGH, "Arquivo .env versionado no repositório (pode conter segredos)"),
    "id_rsa": (SEVERITY_HIGH, "Chave privada SSH versionada no repositório"),
    "keystore.jks": (SEVERITY_HIGH, "Keystore de assinatura Android versionado no repositório"),
    "google-services.json": (SEVERITY_LOW, "Config do Firebase versionada — confirmar se é intencional"),
}


def _redact(line: str) -> str:
    line = line.strip()
    return line[:140] + ("…" if len(line) > 140 else "")


def _rel(path: Path, root: Path) -> str:
    return str(path.relative_to(root)).replace("\\", "/")


def scan_security(root_path: str) -> SecurityScanResult:
    root = Path(root_path)
    result = SecurityScanResult()

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in IGNORED_DIRS and not d.startswith(".")]

        for filename in filenames:
            if len(result.findings) >= MAX_FINDINGS:
                result.truncated = True
                return result

            full_path = Path(dirpath) / filename

            if filename in _SENSITIVE_FILENAMES:
                severity, desc = _SENSITIVE_FILENAMES[filename]
                result.findings.append(SecurityFinding(
                    severity=severity, category="Arquivo sensível versionado",
                    file=_rel(full_path, root), line=None, description=desc,
                ))

            if full_path.suffix.lower() not in TEXT_EXTENSIONS:
                continue
            if result.files_scanned >= MAX_FILES_SCANNED:
                result.truncated = True
                continue

            try:
                if full_path.stat().st_size > MAX_FILE_SIZE_BYTES:
                    continue
                content = full_path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue

            result.files_scanned += 1

            for line_no, line in enumerate(content.splitlines(), start=1):
                for pattern, category, severity, description in _PATTERNS:
                    if pattern.search(line):
                        result.findings.append(SecurityFinding(
                            severity=severity, category=category,
                            file=_rel(full_path, root), line=line_no,
                            description=f"{description} — trecho: `{_redact(line)}`",
                        ))
                        if len(result.findings) >= MAX_FINDINGS:
                            result.truncated = True
                            break
                if len(result.findings) >= MAX_FINDINGS:
                    break

    return result


def summarize(scan: SecurityScanResult) -> dict:
    counts = {SEVERITY_HIGH: 0, SEVERITY_MEDIUM: 0, SEVERITY_LOW: 0}
    for f in scan.findings:
        counts[f.severity] = counts.get(f.severity, 0) + 1

    if counts[SEVERITY_HIGH] > 0:
        risk_level = "alto"
    elif counts[SEVERITY_MEDIUM] > 0:
        risk_level = "médio"
    elif counts[SEVERITY_LOW] > 0:
        risk_level = "baixo"
    else:
        risk_level = "nenhum achado"

    return {
        "risk_level": risk_level,
        "counts": counts,
        "files_scanned": scan.files_scanned,
        "truncated": scan.truncated,
        "findings": [
            {
                "severity": f.severity,
                "category": f.category,
                "file": f.file,
                "line": f.line,
                "description": f.description,
            }
            for f in scan.findings
        ],
    }