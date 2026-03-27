from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def load_transcript_text(file_path: str | None, stdin_text: str | None = None) -> str:
    if file_path:
        return Path(file_path).read_text(encoding="utf-8")
    if stdin_text is not None:
        return stdin_text
    raise ValueError("missing transcript input")


def load_transcript_payload(file_path: str | None, stdin_text: str | None = None) -> Any:
    raw_text = load_transcript_text(file_path, stdin_text).strip()

    if not raw_text:
        raise ValueError("transcript input is empty")

    if "\n" in raw_text:
        lines = [line for line in raw_text.splitlines() if line.strip()]
        if lines and all(line.lstrip().startswith("{") for line in lines):
            return [json.loads(line) for line in lines]

    return json.loads(raw_text)
