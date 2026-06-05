#!/usr/bin/env python3
"""Convert English sentence to ASL gloss and print to stdout.

Usage:
    python scripts/english_to_gloss.py "Where are you going now?"
    # Output: NOW YOU GO WHERE

Can be piped:
    python scripts/english_to_gloss.py "Hello world" | python scripts/send_to_deborah.py
"""

from __future__ import annotations

import sys
from pathlib import Path

# Add project root to path so we can import src.asl_gloss
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from src.asl_gloss.translator import EnglishToASLGlossTranslator


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python english_to_gloss.py \"English sentence\"", file=sys.stderr)
        sys.exit(1)

    sentence = " ".join(sys.argv[1:])
    translator = EnglishToASLGlossTranslator()
    gloss = translator.translate(sentence)
    
    # Print gloss to stdout (for piping)
    print(gloss)


if __name__ == "__main__":
    main()
