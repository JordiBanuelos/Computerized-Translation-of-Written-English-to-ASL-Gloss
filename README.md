# English to ASL Gloss (Spring 2026)

Starter environment for a rule-based system that translates written English into ASL gloss.

## Research Questions 
My research focuses on developing a computational system that translates written English into American Sign Language (ASL) gloss.
## Project Objectives

- Build a prototype English -> ASL gloss pipeline.
- Use rule-based linguistic preprocessing and lexical lookup.
- Evaluate output quality with test cases and human feedback.
- Prepare for integration with a signing/animation system later.

## Repository Layout

```text
Project/
  data/
    lexicon/base_lexicon.csv
    evaluation/dev_sentences.csv
  docs/
    implementation-plan.md
    project-charter.md
  src/
    asl_gloss/
      __init__.py
      cli.py
      lexicon.py
      preprocessing.py
      rules.py
      translator.py
  tests/
    test_translator.py
  requirements.txt
```

## Quick Start

1. Create and activate a virtual environment.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Run the translator CLI.

```bash
python -m src.asl_gloss.cli "Hey Everyone, thanks for making it."
```

python scripts/send_to_deborah.py --browser firefox "$(python scripts/english_to_gloss.py 'Hey Everyone, thanks for making it.')"

3. Run tests.

```bash
pytest -q
python -m pytest tests/test_translator.py -v -s
```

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

https://www.signingsavvy.com/sentences/all


Idea for handling classifers:
CLASSIFIER_BASE = {
    "1": "person/upright object",
    "2": "two people / legs",
    "3": "vehicle",
    "5": "group/spread",
    "B": "flat object",
    "C": "curved object",
    "S": "holding/grasping"
}

CLASSIFIER_MODIFIERS = {
    "FLAT": "flat orientation",
    "BENT": "bent shape",
    "OPEN": "open handshape",
    "CLOSED": "closed handshape"
}