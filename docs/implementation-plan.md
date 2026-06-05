# Implementation Plan (Spring 2026)

## Weeks 1-2: Background + Setup

- Read ASL grammar references and note core transformations.
- Build repository scaffold, CLI, data folders, and baseline tests.
- Define initial evaluation sentences and expected gloss.

Deliverable:
- Running baseline translator with reproducible environment.

## Weeks 3-4: Linguistic Rule Design

- Formalize rule categories:
- Word-order transforms (time/topic first).
- Function-word deletion.
- Lemmatization and verb normalization.
- Negation and WH-question handling.
- Add unit tests for each rule category.

Deliverable:
- Rule specification doc and tested rule engine v1.

## Weeks 5-6: Prototype Expansion

- Expand lexicon from small seed list to domain set.
- Add multi-word expression handling.
- Add parser for sentence types (statement, question, negation).
- Add error logging for unknown tokens.

Deliverable:
- Prototype v2 with improved lexical coverage.

## Weeks 7-9: Evaluation + Feedback

- Build evaluation dataset with English + reference gloss pairs.
- Track token-level accuracy and sentence exact-match rates.
- Review outputs with ASL-fluent reviewers and collect feedback.
- Prioritize high-impact rule updates from error analysis.

Deliverable:
- Evaluation report and prototype v3 improvements.

## Weeks 10-12: Finalization

- Freeze model rules and lexicon version for report reproducibility.
- Write final documentation (method, results, limitations, future work).
- Prepare poster/demo pipeline.

Deliverable:
- Final report, poster content, and demo scripts.

## Architecture Snapshot

1. Input sentence.
2. Normalize and tokenize.
3. Apply grammar rules.
4. Map tokens to ASL gloss via lexicon.
5. Output gloss string.

## Immediate Next Tasks

1. Add 50-100 evaluation sentences in `data/evaluation/dev_sentences.csv`.
2. Expand `data/lexicon/base_lexicon.csv` to your project domain.
3. Add one new test per linguistic rule you introduce.
