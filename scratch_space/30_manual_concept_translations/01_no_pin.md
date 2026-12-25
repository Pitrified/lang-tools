---
status: done
---

# Phase 1 - `sense_review_cli add --no-pin`

## Overview

`add_sense` always writes a `BestSense` pin beside the `SenseAddition`. A translation of an
existing word whose everyday meaning is another concept must not move its card.
Context: [`00_start.md`](00_start.md) Q2.

## Plan

- `sense_review.add_sense(..., pin: bool = True)`: with `pin=False`, write the addition only
  (the `--retract` path already does this).
- `sense_review_cli add --no-pin`; the docs line on `add` in `docs/library/lexicon.md` and
  `docs/guides/missing_senses.md` names it.
- Test in `tests/lexicon/ingestion/test_sense_review.py`: an addition with `pin=False` writes no
  best-sense row and the link applies at build.

## Done when

- `make check` passes.

## What the implementation found

- `docs/guides/missing_senses.md` mentions `add` only for capitalised names, so it needed no
  line; the flag is named in `docs/library/lexicon.md` and the CLI module docstring.
- The test's no-pin case first used *ser*, which passed its link to *são* (a form of *ser*) at
  build and broke the retraction check; it uses *existir*, after the retraction.
