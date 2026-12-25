---
status: planned
---

# Phase 1 - re-check the flagged cards

## Overview

Every card a reviewer of `s0043` to `s0094` marked `!` gets a second review, asking whether a
concept already in the corpus fits the everyday meaning.
Context: [`00_start.md`](00_start.md).

## Plan

- Write the 455 lemma ids (best-sense rows of `s0043` to `s0094` with `edge_case: true`) to
  `data/work/sense_review/keys_29_flagged.txt`.
- Serve `m0015`, `m0016`, `m0017` with `sense_review_cli recheck --keys ... --size 152 --force`;
  one sonnet subagent per batch under the sense-review skill, with the prompt lines of the
  0.15.0 waves, plus: look harder for an existing concept (search en synonyms, not only the
  gloss's head word); when none exists, write a `concept` line to the notes file with the word,
  the meaning, the nearest WordNet class, an en gloss and en members.
- Drop *carbohidrato* through `sense_review_cli drop` (Spanish spelling).
- Review each batch: report, flagged items, the word-class sweep over its additions.
- Commit the curated rows, the labels and notes files.

## Done when

- `m0015` to `m0017` applied and reviewed; the concept lines collected for phase 2.
