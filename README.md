# Computerized Translation of Written English to ASL Gloss

A rule-based system that translates written English into American Sign Language (ASL)
gloss, and (optionally) drives a web-based signing avatar to animate the result.

**Repository:** https://github.com/JordiBanuelos/Computerized-Translation-of-Written-English-to-ASL-Gloss

> Senior-year research project (Spring 2026).

## Overview

English grammar and ASL grammar differ significantly in syntax and structure. Most
accessibility tools produce English captions, but they do not transform text into
ASL-friendly output suitable for signing/animation pipelines. This project converts
English sentences into ASL gloss (the written, uppercase notation used to represent
signs) so the output can be fed into a signing avatar.

**Example:** `"I am going to school tomorrow."` -> `TOMORROW I GO SCHOOL`

## Research Question

How accurately can a rule-based computational system translate written English into
ASL gloss using linguistic preprocessing and lexical lookup?

## Project Objectives

- Build a prototype English -> ASL gloss pipeline.
- Use rule-based linguistic preprocessing and lexical lookup.
- Evaluate output quality with test cases and human feedback.
- Integrate with a signing/animation system (Sign2Me avatar).

## Tech Stack

- **Python 3.11**
- **NLTK** — tokenization, POS tagging, lemmatization
- **Playwright** — browser automation to drive the signing avatar
- **pytest** — test suite
- *(scraper only)* `requests` + `beautifulsoup4` for collecting evaluation data

## Repository Layout

```text
Project/
  data/
    lexicon/
      base_lexicon.csv              # English -> ASL gloss word mappings
    evaluation/
      dev_sentences.csv             # ~2,000 sentences w/ expected gloss (ground truth)
      dev_sentences_old.csv         # legacy test cases (used by test suite)
      signingsavvy_sentences.json   # scraped evaluation data
  docs/
    implementation-plan.md
    project-charter.md
  scripts/
    english_to_gloss.py             # CLI wrapper: English -> gloss (pipeable)
    send_to_deborah.py              # drive the Sign2Me signing avatar in a browser
    Data_From_online.py             # scrape signingsavvy.com for evaluation data
    setup_env.sh                    # create venv + install requirements
  src/
    asl_gloss/
      __init__.py
      cli.py                        # command-line interface
      lexicon.py                    # load/lookup the CSV lexicon
      preprocessing.py              # normalize text, expand contractions, tokenize
      rules.py                      # grammar rule engine (ASL reordering, core logic)
      translator.py                 # orchestrates the full pipeline
  tests/
    test_translator.py
  requirements.txt
```

## How It Works

The translator runs a multi-pass pipeline (`src/asl_gloss/`):

1. **Normalize & tokenize** (`preprocessing.py`) — lowercase, expand contractions
   ("can't" -> "can not"), split into word tokens.
2. **Detect features** (`rules.py`) — flag WH-questions, negation, and time markers.
3. **Lexical cleanup** (`rules.py`) — drop articles/copulas/prepositions, lemmatize
   verbs ("going" -> "go"), map pronouns and adverbs.
4. **Reorder into ASL order** (`rules.py`) — time markers move to the front, WH-words
   move to the end (TIME + CONTENT + WH).
5. **Lookup & format** (`lexicon.py` + `translator.py`) — map tokens to gloss via the
   CSV lexicon and emit an uppercase, space-joined string.

## Quick Start

1. Create and activate a virtual environment, then install dependencies.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

(Or run `bash scripts/setup_env.sh`.)

2. Run the translator CLI.

```bash
python -m src.asl_gloss.cli "Hey Everyone, thanks for making it."
```

3. Run tests (reports a pass rate against the evaluation CSV).

```bash
pytest -q
python -m pytest tests/test_translator.py -v -s
```

## Signing Avatar (Sign2Me)

The full pipeline can send the generated gloss to the **Sign2Me** web avatar, which
animates the signs. `scripts/send_to_deborah.py` automates a browser (via Playwright)
to type the gloss into the avatar page and click "See it."

> Note: the avatar host moved from the old Deborah page to Sign2Me
> (`https://sign2me.aslproject.com/index.html`). The script targets the new site's
> input field (`#signInput`) and button (`#btnGenerate`), and waits for the page's
> vocabulary to finish loading before submitting (the page clears the textarea during
> its async startup).

End-to-end (English -> gloss -> avatar):

```bash
python scripts/send_to_deborah.py --browser firefox "$(python scripts/english_to_gloss.py 'Hey Everyone, thanks for making it.')"
```

Or pipe the two scripts:

```bash
python scripts/english_to_gloss.py "Where are you going now?" | python scripts/send_to_deborah.py -b chrome
```

Options for `send_to_deborah.py`:
- `-b, --browser` — `chrome` (default), `firefox`, `safari`, `edge`, or `chromium`
- `--headless` — run without a visible browser window
- `DEBORAH_URL` env var — override the avatar page URL

## Evaluation Data

Ground-truth sentence pairs live in `data/evaluation/`. Additional pairs can be
collected from Signing Savvy:

- Source: https://www.signingsavvy.com/sentences/all
- Scraper: `python scripts/Data_From_online.py` (writes CSV + JSON to `data/evaluation/`)
  - Requires `requests` and `beautifulsoup4` (`pip install requests beautifulsoup4`).

## Example

Input:

```text
I am going to school tomorrow.
```

Output:

```text
TOMORROW I GO SCHOOL
```

## Next Build Targets

- Improve grammar rules (topic-comment structure, WH-questions, negation scope).
- Expand lexicon coverage and multi-word expressions.
- Add metric tracking (token accuracy, sentence-level exact match).
- Collect ASL expert feedback and update rules accordingly.
- Handle classifiers (see notes below).

### Idea for handling classifiers

```python
CLASSIFIER_BASE = {
    "1": "person/upright object",
    "2": "two people / legs",
    "3": "vehicle",
    "5": "group/spread",
    "B": "flat object",
    "C": "curved object",
    "S": "holding/grasping",
}

CLASSIFIER_MODIFIERS = {
    "FLAT": "flat orientation",
    "BENT": "bent shape",
    "OPEN": "open handshape",
    "CLOSED": "closed handshape",
}
```
