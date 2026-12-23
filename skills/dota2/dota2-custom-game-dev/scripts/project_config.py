"""Read the JSON and JSONC project files used by both Dota detectors."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def load_json(path: Path) -> dict[str, Any] | None:
    try:
        text = path.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        return None
    except (OSError, UnicodeError) as exc:
        return {"_error": str(exc)}
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        try:
            data = json.loads(strip_jsonc(text))
        except json.JSONDecodeError as exc:
            return {"_error": f"{exc.msg} at line {exc.lineno}, column {exc.colno}"}
    if not isinstance(data, dict):
        return {"_error": "Expected a JSON object"}
    return data


def strip_jsonc(text: str) -> str:
    out: list[str] = []
    i = 0
    in_string = False
    quote = ""
    while i < len(text):
        ch = text[i]
        nxt = text[i + 1] if i + 1 < len(text) else ""
        if in_string:
            out.append(ch)
            if ch == "\\" and nxt:
                out.append(nxt)
                i += 2
                continue
            if ch == quote:
                in_string = False
            i += 1
            continue
        if ch in ("'", '"'):
            in_string = True
            quote = ch
            out.append(ch)
            i += 1
            continue
        if ch == "/" and nxt == "/":
            i = text.find("\n", i)
            if i == -1:
                break
            out.append("\n")
            i += 1
            continue
        if ch == "/" and nxt == "*":
            end = text.find("*/", i + 2)
            if end == -1:
                out.append(text[i:])
                break
            out.append(" ")
            i = end + 2
            continue
        if ch in "]}":
            j = len(out) - 1
            while j >= 0 and out[j].isspace():
                j -= 1
            if j >= 0 and out[j] == ",":
                out[j] = " "
        out.append(ch)
        i += 1
    return "".join(out)


def load_package(root: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    path = root / "package.json"
    package = load_json(path)
    if package is None:
        return {"path": None, "found": False}, {}
    info = {"path": str(path), "found": True}
    if "_error" in package:
        return {**info, "error": package["_error"]}, {}
    scripts = package.get("scripts", {})
    if not isinstance(scripts, dict) or any(not isinstance(v, str) for v in scripts.values()):
        return {**info, "error": "Expected scripts to map names to commands"}, {}
    return info, package
