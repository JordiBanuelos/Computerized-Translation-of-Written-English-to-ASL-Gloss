"""Lexicon loading and lookup utilities."""

from __future__ import annotations

import csv
from pathlib import Path


def default_lexicon_path() -> Path:
    root = Path(__file__).resolve().parents[2]
    return root / "data" / "lexicon" / "base_lexicon.csv"


def load_lexicon(path: Path | None = None) -> dict[str, str]:
    lexicon_path = path or default_lexicon_path()
    mapping: dict[str, str] = {}
    with lexicon_path.open("r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            english = row["english"].strip().lower()
            gloss = row["gloss"].strip().upper()
            if english:
                mapping[english] = gloss
    return mapping

