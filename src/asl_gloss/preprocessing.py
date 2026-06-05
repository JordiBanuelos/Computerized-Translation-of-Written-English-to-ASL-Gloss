"""Text normalization utilities for the translation pipeline."""

from __future__ import annotations

import re

import nltk
from nltk.tokenize import word_tokenize

# ---------- legacy pattern kept as fallback ----------
TOKEN_PATTERN = re.compile(r"[a-zA-Z']+|\d+")

CONTRACTIONS = {
    "can't": "can not",
    "won't": "will not",
    "don't": "do not",
    "doesn't": "does not",
    "didn't": "did not",
    "isn't": "is not",
    "aren't": "are not",
    "wasn't": "was not",
    "weren't": "were not",
    "i'm": "i am",
    "you're": "you are",
    "they're": "they are",
    "we're": "we are",
    "it's": "it is",
    "he's": "he is",
    "she's": "she is",
    "that's": "that is",
    "there's": "there is",
    "what's": "what is",
    "who's": "who is",
    "where's": "where is",
    "i've": "i have",
    "you've": "you have",
    "we've": "we have",
    "they've": "they have",
    "i'll": "i will",
    "you'll": "you will",
    "he'll": "he will",
    "she'll": "she will",
    "we'll": "we will",
    "they'll": "they will",
    "i'd": "i would",
    "you'd": "you would",
    "he'd": "he would",
    "she'd": "she would",
    "we'd": "we would",
    "they'd": "they would",
    "couldn't": "could not",
    "shouldn't": "should not",
    "wouldn't": "would not",
    "hasn't": "has not",
    "haven't": "have not",
    "hadn't": "had not",
    "let's": "let us",
}


def normalize_text(text: str) -> str:
    """Lowercases and normalizes punctuation for stable tokenization."""
    normalized = text.lower().replace("\u2019", "'").strip()
    for contraction, expanded in CONTRACTIONS.items():
        normalized = normalized.replace(contraction, expanded)
    return normalized


def tokenize(text: str) -> list[str]:
    """Tokenize text using NLTK's word_tokenize.

    Uses NLTK for smarter splitting, then filters to keep only
    alphabetic / numeric tokens (removes punctuation tokens).
    """
    raw_tokens = word_tokenize(text)
    # Keep only alphabetic words and numbers (drop punctuation tokens)
    return [t for t in raw_tokens if re.match(r"[a-zA-Z']+$|^\d+$", t)]

