#!/usr/bin/env python3
"""Credential loading helpers for x-agent-helper.

Priority:
1) Environment variables
2) ~/.config/x-agent-helper/credentials.json
3) ~/.config/x-agent/credentials.json (legacy)
"""

from __future__ import annotations
import json
import os
from pathlib import Path
from typing import Dict, Optional

_PATHS = [
    Path.home() / ".config" / "x-agent-helper" / "credentials.json",
    Path.home() / ".config" / "x-agent" / "credentials.json",  # legacy
]


def _read_json(path: Path) -> Dict[str, str]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text())
    except Exception:
        return {}


def load_credentials() -> Dict[str, str]:
    data: Dict[str, str] = {}
    for p in _PATHS:
        data.update(_read_json(p))

    env_map = {
        "consumer_key": os.getenv("X_CONSUMER_KEY"),
        "consumer_secret": os.getenv("X_CONSUMER_SECRET"),
        "access_token": os.getenv("X_ACCESS_TOKEN"),
        "access_token_secret": os.getenv("X_ACCESS_TOKEN_SECRET"),
        "rapidapi_key": os.getenv("RAPIDAPI_KEY"),
        "rapidapi_host": os.getenv("RAPIDAPI_HOST"),
    }

    for k, v in env_map.items():
        if v:
            data[k] = v

    if not data.get("rapidapi_host"):
        data["rapidapi_host"] = "twitter241.p.rapidapi.com"

    return data


def require_fields(data: Dict[str, str], fields: list[str], hint: Optional[str] = None) -> None:
    missing = [f for f in fields if not data.get(f)]
    if not missing:
        return
    msg = f"Missing required credentials: {', '.join(missing)}"
    if hint:
        msg += f"\n{hint}"
    raise SystemExit(msg)
