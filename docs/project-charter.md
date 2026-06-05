# Project Charter

## Title

Computerized Translation of Written English to ASL Gloss

## Problem

English grammar and ASL grammar differ in syntax and structure. Most accessibility tools produce English captions, but they do not reliably transform text into ASL-friendly output for animation pipelines.

## Significance

An English-to-gloss converter can improve accessibility in education, emergency communication, and public information systems for Deaf and hard-of-hearing users.

## Research Question

How accurately can a rule-based computational system translate written English into ASL gloss using linguistic preprocessing and lexical lookup?

## Scope for This Starter Version

- Rule-based translation prototype.
- Lexical lookup in CSV lexicon.
- Baseline evaluation set with expected gloss strings.
- CLI for quick experimentation.

## Out of Scope (for now)

- Full ASL linguistic coverage.
- Neural translation models.
- Direct avatar/animation rendering integration.
