---
status: done
---

# Phase 2 - concept additions

## Overview

The meanings no concept covers become new concepts, after the user reads the proposals.
Context: [`00_start.md`](00_start.md) Q1; depends on [`01_recheck.md`](01_recheck.md).

## Plan

- Collect the `concept` notes lines of `m0015` to `m0017` into `02.1_proposals.md` here: one
  row per concept (source key, lexfile, gloss, en members, the pt words it serves); merge
  duplicates.
- Stop for the user's read; strike or edit rows as answered.
- Write the accepted rows to `data/curated/concept_additions.jsonl` with a small script
  (`status: accepted`, `model: manual`, `batch: 29_card_sense_leftovers`), then link the pt
  words with `sense_review_cli add` (which pins).
- `docs/library/lexicon.md`: the curated-inputs table says the file is written by hand or from
  a reviewed proposal.

## Done when

- The accepted concepts exist after a rebuild and the pt cards show them.

## What the implementation found

- `sense_review_cli add` checks the concept against the built store, so a new concept needs a
  rebuild before a word can link to it. The concepts were written, the corpus rebuilt and
  re-parquetized, then the 24 pt words linked and pinned.
