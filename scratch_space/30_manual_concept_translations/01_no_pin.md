---
status: planned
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
