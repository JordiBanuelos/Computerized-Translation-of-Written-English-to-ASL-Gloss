"""Rule-based grammar transforms from English tokens to ASL-like order.

Pipeline overview (5 passes):
    Pass 1  – Normalize    (handled by preprocessing.py)
    Pass 2  – Detect       sentence features (question?, time?, negation?)
    Pass 3  – Clean        remove function words, simplify prepositions, lemmatize
    Pass 4  – Reorder      time-first, WH-end, topic-comment
    Pass 5  – Format       (handled by translator.py — uppercasing + join)
"""

from __future__ import annotations

from dataclasses import dataclass, field

import nltk
from nltk.stem import WordNetLemmatizer
from nltk.corpus import wordnet


# ════════════════════════════════════════════════════════════════════
# Constants – word categories used by the rule engine
# ════════════════════════════════════════════════════════════════════

# Rule 1: articles to remove (ASL does not use articles)
ARTICLES = {"a", "an", "the"}

# Rule 2: auxiliary / copula verbs to remove
COPULA_VERBS = {"am", "is", "are", "was", "were", "be", "been", "being"}
DROP_AUXILIARIES = {"do", "does", "did"}
DROP_MODALS = {"can", "must", "should", "will", "would", "could", "shall"}

# Rule 4: time markers — moved to the front of the sentence
# Only include words that are ALWAYS time references
TIME_MARKERS = {
    "yesterday", "today", "tomorrow", "now", "later",
    "morning", "afternoon", "evening", "tonight",
}

# Rule 5: WH question words — moved to the end of the sentence
WH_WORDS = {"who", "what", "where", "when", "why", "how", "which"}

# Rule 6: negation words — explicitly preserved in output
NEGATION_WORDS = {"not", "never", "no", "nobody", "nothing", "none"}

# Rule 7: pronoun mapping (ASL often uses object-form pronouns)
PRONOUN_MAP: dict[str, str] = {
    "i": "I",
    "us": "us",  # Prevent lemmatizer from converting "us" to "u"
}

# Rule 8: prepositions to drop (meaning is usually clear without them)
DROP_PREPOSITIONS = {"to", "at", "of", "for", "in", "on", "from", "about", "with", "by", "onto"}

# Rule 9: possessive pronouns to drop (context usually makes ownership clear)
# Note: "your" is kept because it often provides important context in questions
DROP_POSSESSIVES = {"my", "his", "her", "its", "our", "their"}

# Rule 10: demonstratives and other function words to drop
DROP_DEMONSTRATIVES = {"this", "that", "these", "those", "than"}

# Rule 11: adverb-to-adjective mapping (ASL often uses adjective forms)
ADVERB_TO_ADJ = {
    "loudly": "loud",
    "quietly": "quiet",
    "quickly": "quick",
    "slowly": "slow",
    "happily": "happy",
    "sadly": "sad",
    "angrily": "angry",
    "badly": "bad",
    "easily": "easy",
    "heavily": "heavy",
    "lightly": "light",
}

# Override map for irregular verbs NLTK's lemmatizer misses
ASL_OVERRIDE_MAP: dict[str, str] = {
    "saw": "see",
    "spoke": "speak",
    "chose": "choose",
    "drove": "drive",
    "wrote": "write",
    "rode": "ride",
    "woke": "wake",
    "wore": "wear",
    "broke": "break",
    "froze": "freeze",
}

# ════════════════════════════════════════════════════════════════════
# NLTK helpers
# ════════════════════════════════════════════════════════════════════

_lemmatizer = WordNetLemmatizer()


def _penn_to_wordnet(tag: str) -> str | None:
    """Convert a Penn Treebank POS tag to a WordNet POS constant.

    Returns ``None`` when the tag has no useful WordNet mapping.
    """
    if tag.startswith("V"):
        # VBN (past participle) often functions as an adjective
        # e.g. "I am tired" — keep "tired" intact by treating as ADJ.
        if tag == "VBN":
            return wordnet.ADJ
        return wordnet.VERB
    if tag.startswith("N"):
        return wordnet.NOUN
    if tag.startswith("J"):
        return wordnet.ADJ
    if tag.startswith("R"):
        return wordnet.ADV
    return None


def _pos_tag_tokens(tokens: list[str]) -> list[tuple[str, str]]:
    """Return ``(token, Penn-POS)`` pairs using the NLTK perceptron tagger."""
    return nltk.pos_tag(tokens)


# ════════════════════════════════════════════════════════════════════
# Pass 2 — Feature detection
# ════════════════════════════════════════════════════════════════════

@dataclass
class SentenceFeatures:
    """Detected linguistic features used to guide later passes."""
    has_wh_question: bool = False
    has_negation: bool = False
    has_time_marker: bool = False
    time_tokens: list[str] = field(default_factory=list)
    wh_tokens: list[str] = field(default_factory=list)
    negation_tokens: list[str] = field(default_factory=list)


def _detect_features(tokens: list[str]) -> SentenceFeatures:
    """Pass 2 — Scan tokens and flag sentence-level features.

    This runs *before* any tokens are removed so detection is accurate.
    """
    features = SentenceFeatures()

    for token in tokens:
        if token in WH_WORDS:
            features.has_wh_question = True
            features.wh_tokens.append(token)
        if token in NEGATION_WORDS:
            features.has_negation = True
            features.negation_tokens.append(token)
        if token in TIME_MARKERS:
            features.has_time_marker = True
            features.time_tokens.append(token)

    return features


# ════════════════════════════════════════════════════════════════════
# Pass 3 — Lexical cleanup (Rule 3: lemmatization helper)
# ════════════════════════════════════════════════════════════════════

def _lemmatize_token(token: str, pos_tag: str | None = None) -> str:
    """Lemmatize a single token using NLTK ``WordNetLemmatizer``.

    Fallback chain:  pronoun map → ASL override → adverb map → NLTK lemmatizer.
    """
    # Rule 7 — pronoun mapping (checked first, ASL-specific)
    if token in PRONOUN_MAP:
        return PRONOUN_MAP[token]

    # ASL override for irregular verbs NLTK gets wrong
    if token in ASL_OVERRIDE_MAP:
        return ASL_OVERRIDE_MAP[token]

    # Rule 10 — adverb to adjective mapping
    if token in ADVERB_TO_ADJ:
        return ADVERB_TO_ADJ[token]

    # NLTK WordNet lemmatizer (POS-aware when possible)
    wn_pos = _penn_to_wordnet(pos_tag) if pos_tag else None
    if wn_pos:
        return _lemmatizer.lemmatize(token, pos=wn_pos)

    # Fallback: try verb first, then noun
    verb_form = _lemmatizer.lemmatize(token, pos=wordnet.VERB)
    if verb_form != token:
        return verb_form
    return _lemmatizer.lemmatize(token, pos=wordnet.NOUN)


def _lexical_cleanup(tagged: list[tuple[str, str]]) -> list[str]:
    """Pass 3 — Remove function words, simplify prepositions, lemmatize.

    Applies rules 1-3, 6-8 in a single ordered sweep through the tokens.
    """
    cleaned: list[str] = []
    idx = 0

    while idx < len(tagged):
        token, pos = tagged[idx]

        # Rule 1 — article removal
        if token in ARTICLES:
            idx += 1
            continue

        # Rule 2 — auxiliary / copula removal
        if token in COPULA_VERBS or token in DROP_AUXILIARIES or token in DROP_MODALS:
            idx += 1
            continue

        # Rule 8 — preposition simplification
        if token in DROP_PREPOSITIONS:
            idx += 1
            continue

        # Rule 9 — possessive pronoun removal
        if token in DROP_POSSESSIVES:
            idx += 1
            continue

        # Multi-word collapse: "going to X" → "go X"
        if token == "going" and idx + 1 < len(tagged) and tagged[idx + 1][0] == "to":
            cleaned.append("go")
            idx += 2
            continue

        # Rule 6 — negation preservation (keep negation words as-is)
        if token in NEGATION_WORDS:
            cleaned.append(token)
            idx += 1
            continue

        # Rule 3 + 7 — lemmatize (includes pronoun mapping)
        cleaned.append(_lemmatize_token(token, pos))
        idx += 1

    return cleaned


# ════════════════════════════════════════════════════════════════════
# Pass 4 — Reorder
# ════════════════════════════════════════════════════════════════════

def _reorder(tokens: list[str], features: SentenceFeatures) -> list[str]:
    """Pass 4 — Rearrange tokens into ASL-style word order.

    Order:  TIME  +  TOPIC / CONTENT  +  WH-word (if question)
    
    Exception: When negation is present, time stays at the end for emphasis.
    """
    # Rule 4 — pull time markers to the front (unless negation present)
    time_tokens = [t for t in tokens if t in TIME_MARKERS]
    content_tokens = [t for t in tokens if t not in TIME_MARKERS]

    # If negation is present, keep time at the end (emphasis on negation)
    if features.has_negation:
        ordered = content_tokens + time_tokens
    else:
        ordered = time_tokens + content_tokens

    # Rule 5 — move WH-words to the end for questions
    if features.has_wh_question:
        wh_found = [t for t in ordered if t in WH_WORDS]
        rest = [t for t in ordered if t not in WH_WORDS]
        ordered = rest + wh_found

    return ordered


# ════════════════════════════════════════════════════════════════════
# Deduplication helper
# ════════════════════════════════════════════════════════════════════

def _deduplicate(tokens: list[str]) -> list[str]:
    """Remove consecutive duplicate tokens."""
    deduped: list[str] = []
    for token in tokens:
        if deduped and deduped[-1] == token:
            continue
        deduped.append(token)
    return deduped


# ════════════════════════════════════════════════════════════════════
# Public entry point
# ════════════════════════════════════════════════════════════════════

def apply_grammar_rules(tokens: list[str]) -> list[str]:
    """Apply the full ASL rule-based transformation pipeline.

    Pass 2 → Detect sentence features (time? question? negation?)
    Pass 3 → POS-tag, then remove function words and lemmatize
    Pass 4 → Reorder (time-first, WH-end)
    Dedupe → Remove consecutive duplicates
    """
    # ── Pass 2: detect features on the raw tokens ──
    features = _detect_features(tokens)

    # ── Pass 3: POS-tag all tokens, then clean ──
    tagged = _pos_tag_tokens(tokens)
    cleaned = _lexical_cleanup(tagged)

    

    # ── Pass 4: reorder based on detected features ──
    reordered = _reorder(cleaned, features)

    # ── Final: remove consecutive duplicates ──
    return _deduplicate(reordered)

