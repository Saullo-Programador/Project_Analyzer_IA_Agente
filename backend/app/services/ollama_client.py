"""
Cliente simples para o Ollama local.

Não usa nenhuma lib de terceiros além do httpx — propositalmente
simples, pra rodar bem em hardware modesto.
"""
from __future__ import annotations

import os

import httpx

OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2:3b")
OLLAMA_TIMEOUT_SECONDS = float(os.environ.get("OLLAMA_TIMEOUT_SECONDS", "300"))


class OllamaError(RuntimeError):
    pass


async def is_ollama_available() -> bool:
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            resp = await client.get(f"{OLLAMA_HOST}/api/tags")
            return resp.status_code == 200
    except httpx.HTTPError:
        return False


async def generate(prompt: str, model: str | None = None, temperature: float = 0.2) -> str:
    """
    Chama /api/generate no Ollama e devolve o texto gerado.

    temperature baixa de propósito: queremos um relatório factual,
    baseado nas evidências coletadas pelo scanner — não criatividade.
    """
    payload = {
        "model": model or OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": temperature,
            "num_ctx": 8192,
        },
    }

    try:
        async with httpx.AsyncClient(timeout=OLLAMA_TIMEOUT_SECONDS) as client:
            resp = await client.post(f"{OLLAMA_HOST}/api/generate", json=payload)
            resp.raise_for_status()
            data = resp.json()
            return data.get("response", "").strip()
    except httpx.ConnectError as exc:
        raise OllamaError(
            f"Não foi possível conectar ao Ollama em {OLLAMA_HOST}. "
            "Verifique se ele está rodando (`ollama serve`) e se o modelo "
            f"'{model or OLLAMA_MODEL}' foi baixado (`ollama pull {model or OLLAMA_MODEL}`)."
        ) from exc
    except httpx.TimeoutException as exc:
        raise OllamaError(
            f"O Ollama demorou mais que {OLLAMA_TIMEOUT_SECONDS:.0f}s para responder. "
            "Isso costuma acontecer com modelos maiores em hardware modesto, ou quando "
            "duas análises rodam ao mesmo tempo. Aumente OLLAMA_TIMEOUT_SECONDS no .env "
            "se o modelo for grande, ou tente novamente."
        ) from exc
    except httpx.HTTPStatusError as exc:
        raise OllamaError(f"Ollama retornou erro HTTP {exc.response.status_code}: {exc.response.text}") from exc
