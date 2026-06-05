"""Main translation pipeline."""

from __future__ import annotations

from pathlib import Path

from .lexicon import load_lexicon
from .preprocessing import normalize_text, tokenize
from .rules import apply_grammar_rules


class EnglishToASLGlossTranslator:
    """Baseline English to ASL gloss translator."""

    def __init__(self, lexicon_path: str | Path | None = None) -> None:
        path = Path(lexicon_path) if lexicon_path else None
        self.lexicon = load_lexicon(path)

    def translate(self, sentence: str) -> str:
        normalized = normalize_text(sentence)
        tokens = tokenize(normalized)
        transformed = apply_grammar_rules(tokens)
        gloss_tokens = [self.lexicon.get(token, token.upper()) for token in transformed]
        return " ".join(gloss_tokens)