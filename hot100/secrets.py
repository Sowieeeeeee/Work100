"""本地密钥存储（DESIGN_v3 §6.1）。

key 只进 `data/secrets.json`（已在 .gitignore），不进 config.json；
任何 GET 响应只回掩码，日志不记 key。dsh 后端下我方不存 key。
"""
from __future__ import annotations

import json
import os
from pathlib import Path

from .config import DATA


def secrets_path() -> Path:
    return DATA / "secrets.json"


def load_secrets(path: Path | None = None) -> dict:
    path = path or secrets_path()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def save_secrets(data: dict, path: Path | None = None) -> None:
    path = path or secrets_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    try:
        os.chmod(tmp, 0o600)
    except OSError:
        pass
    tmp.replace(path)


def get_api_key(path: Path | None = None) -> str:
    return str(load_secrets(path).get("coach_api_key") or "")


def set_api_key(key: str, path: Path | None = None) -> None:
    data = load_secrets(path)
    if key:
        data["coach_api_key"] = key
    else:
        data.pop("coach_api_key", None)
    save_secrets(data, path)


def key_mask(key: str) -> str:
    if not key:
        return ""
    return "****" + key[-4:] if len(key) >= 4 else "****"