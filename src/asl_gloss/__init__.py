"""English to ASL gloss translation package."""

import nltk as _nltk

# ── Ensure required NLTK data is available on first import ──
_NLTK_PACKAGES = [
    "punkt_tab",
    "averaged_perceptron_tagger_eng",
    "wordnet",
    "omw-1.4",
]

for _pkg in _NLTK_PACKAGES:
    _nltk.download(_pkg, quiet=True)

from .translator import EnglishToASLGlossTranslator

__all__ = ["EnglishToASLGlossTranslator"]

