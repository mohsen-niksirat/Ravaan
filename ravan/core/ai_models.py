"""Explicit provider discovery without submitting user text."""

from __future__ import annotations

import json
import urllib.request
from urllib.parse import urlsplit

from .ai import list_ollama_models
from .network import open_request


def list_provider_models(provider: str, endpoint: str, key: str) -> list[str]:
    base = endpoint.strip().rstrip("/")
    if provider == "ollama":
        return list_ollama_models(base)
    if not key.strip():
        raise ValueError("Missing API key")
    url = urlsplit(base)
    if not url.hostname or url.username or url.password or url.query or url.fragment:
        raise ValueError("Invalid provider URL")
    if url.scheme != "https" and not (
        url.scheme == "http" and url.hostname in {"localhost", "127.0.0.1", "::1"}
    ):
        raise ValueError("Remote providers require HTTPS")
    request = urllib.request.Request(base + "/models")
    request.add_unredirected_header("Authorization", "Bearer " + key.strip())
    with open_request(request, timeout=8) as response:
        payload = json.loads(response.read(4_000_000))
    rows = payload.get("data") if isinstance(payload, dict) else None
    if not isinstance(rows, list):
        raise ValueError("Unsupported model list")
    return sorted(
        {
            row["id"].strip()
            for row in rows
            if isinstance(row, dict) and isinstance(row.get("id"), str) and row["id"].strip()
        }
    )
