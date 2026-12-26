"""Built-in and user-persisted refactoring/renaming presets for repren."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Preset:
    """A named collection of replacement rules and optional default flags."""

    name: str
    description: str
    patterns: list[tuple[str, str]]
    literal: bool = False
    at_once: bool = False
    names_only: bool = False
    renames_only: bool = False
    extra: dict[str, Any] = field(default_factory=dict)

    def to_patterns_str(self) -> str:
        """Render preset patterns in repren tab-separated pattern format."""
        return "\n".join(f"{src}\t{dst}" for src, dst in self.patterns) + "\n"


BUILTIN_PRESETS: dict[str, Preset] = {
    "win-safe-names": Preset(
        name="win-safe-names",
        description="Sanitize illegal Windows filename chars (<>:\"/\\|?*) and collapse spaces",
        patterns=[
            (r'[<>:"/\\|?*]+', "_"),
            (r" {2,}", " "),
            (r"[. ]+$", ""),
        ],
        names_only=True,
        renames_only=True,
    ),
    "fullwidth-ascii": Preset(
        name="fullwidth-ascii",
        description="Convert fullwidth ASCII digits/letters/spaces (０-９Ａ-Ｚａ-ｚ) to halfwidth",
        patterns=[
            ("\u3000", " "),
            *[
                (chr(0xFF01 + i), chr(0x21 + i))
                for i in range(94)  # U+FF01..U+FF5E -> '!'..'~'
            ],
        ],
        literal=True,
    ),
    "crlf-to-lf": Preset(
        name="crlf-to-lf",
        description="Convert Windows CRLF line endings to Unix LF",
        patterns=[(r"\r\n", r"\n")],
        at_once=True,
    ),
    "lf-to-crlf": Preset(
        name="lf-to-crlf",
        description="Convert Unix LF line endings to Windows CRLF",
        patterns=[(r"(?<!\r)\n", r"\r\n")],
        at_once=True,
    ),
    "trim-trailing": Preset(
        name="trim-trailing",
        description="Strip trailing spaces and tabs from every line",
        patterns=[(r"[ \t]+(?=\r?\n|$)", "")],
    ),
    "collapse-blank-lines": Preset(
        name="collapse-blank-lines",
        description="Collapse 3+ consecutive blank lines into a single blank line",
        patterns=[(r"(\r?\n){3,}", r"\1\1")],
        at_once=True,
    ),
}


def default_preset_file() -> Path:
    """Return the default user preset JSON path (Windows %APPDATA% or ~/.config)."""
    if os.name == "nt":
        appdata = os.environ.get("APPDATA")
        if appdata:
            return Path(appdata) / "repren" / "presets.json"
    return Path.home() / ".config" / "repren" / "presets.json"


def load_user_presets(preset_file: str | Path | None = None) -> dict[str, Preset]:
    """Load user-saved presets from JSON file; returns empty dict if not found."""
    path = Path(preset_file) if preset_file else default_preset_file()
    if not path.is_file():
        return {}
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError(f"Invalid preset file format (expected JSON object): {path}")
    out: dict[str, Preset] = {}
    for name, item in raw.items():
        if not isinstance(item, dict):
            continue
        pats = [
            (str(pair[0]), str(pair[1]))
            for pair in item.get("patterns", [])
            if isinstance(pair, (list, tuple)) and len(pair) == 2
        ]
        out[name] = Preset(
            name=name,
            description=str(item.get("description", "User preset")),
            patterns=pats,
            literal=bool(item.get("literal", False)),
            at_once=bool(item.get("at_once", False)),
            names_only=bool(item.get("names_only", False)),
            renames_only=bool(item.get("renames_only", False)),
        )
    return out


def save_user_preset(
    preset: Preset,
    preset_file: str | Path | None = None,
) -> Path:
    """Persist a user preset to JSON atomically and return the file path."""
    path = Path(preset_file) if preset_file else default_preset_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    existing: dict[str, Any] = {}
    if path.is_file():
        try:
            loaded = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                existing = loaded
        except (OSError, ValueError):
            existing = {}

    existing[preset.name] = {
        "description": preset.description,
        "patterns": [[src, dst] for src, dst in preset.patterns],
        "literal": preset.literal,
        "at_once": preset.at_once,
        "names_only": preset.names_only,
        "renames_only": preset.renames_only,
    }
    tmp_path = path.with_suffix(".tmp")
    tmp_path.write_text(json.dumps(existing, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp_path, path)
    return path


def resolve_preset(name: str, preset_file: str | Path | None = None) -> Preset | None:
    """Resolve *name* from user presets first, then built-in presets."""
    user = load_user_presets(preset_file)
    if name in user:
        return user[name]
    return BUILTIN_PRESETS.get(name)


def list_all_presets(preset_file: str | Path | None = None) -> list[tuple[str, str, str]]:
    """Return sorted ``(name, source, description)`` tuples for all available presets."""
    user = load_user_presets(preset_file)
    rows: list[tuple[str, str, str]] = []
    for name, p in BUILTIN_PRESETS.items():
        if name not in user:
            rows.append((name, "builtin", p.description))
    for name, p in user.items():
        rows.append((name, "user", p.description))
    rows.sort(key=lambda r: r[0])
    return rows
