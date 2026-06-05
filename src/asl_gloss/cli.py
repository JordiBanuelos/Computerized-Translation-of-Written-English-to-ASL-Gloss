"""Command line interface for English to ASL gloss translation."""

from __future__ import annotations

import argparse

from .translator import EnglishToASLGlossTranslator


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Translate English text into baseline ASL gloss."
    )
    parser.add_argument(
        "sentence",
        nargs="?",
        help="Sentence to translate. If omitted, interactive prompt is used.",
    )
    args = parser.parse_args()

    sentence = args.sentence
    if sentence is None:
        sentence = input("Enter English sentence: ").strip()

    translator = EnglishToASLGlossTranslator()
    print(translator.translate(sentence))


if __name__ == "__main__":
    main()

