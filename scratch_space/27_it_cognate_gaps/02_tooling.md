---
status: done
---

# Phase 2 - the review tooling

## Overview

The module, command line, skill and rulebook page for the review, built on the pattern of the
shared-meaning review. No batches run in this phase.
Context: [`00_start.md`](00_start.md); the rules are in [`01_rulebook.md`](01_rulebook.md).

## Goals

1. `src/lang_tools/lexicon/ingestion/cognate_gap_review.py`: worklist, batches, label parsing
   and validation, apply, status, gold agreement.
2. `src/lang_tools/lexicon/ingestion/cognate_gap_review_cli.py`: `worklist`, `serve`, `apply`,
   `status`, `gold`.
3. `.claude/skills/cognate-gap-review/SKILL.md`, on the pattern of
   `.claude/skills/shared-meaning-review/SKILL.md`.
4. `docs/guides/cognate_gap_review.md`: the rulebook text of `01_rulebook.md` (its Draft
   section), linked from `mkdocs.yml` beside "Reviewing shared meanings".
5. Tests in `tests/lexicon/ingestion/test_cognate_gap_review.py`, on the seed-free style of
   `test_shared_meaning_review.py` (a small store built from models).

## Plan

- **Worklist**: for every card of `meaning_review.drill_cards(store)`, the `cognate` look-alikes
  in it (`store.get_lookalikes_for_lemma(id, languages=["it"], kinds=["cognate"])`) whose part
  of speech is the card's and which have no sense on the card's `concept_id`. One item per
  (pt lemma, it lemma) pair, keyed `{pt_lemma_id}:{it_lemma_id}`, ordered by level C1, C2, B2,
  B1, A2, A1, then no level (reuse `meaning_review.LEVEL_ORDER`), then pt text.
  Gold pairs first, like the shared-meaning worklist, from `data/curated/cognate_gap_gold.jsonl`
  when the file exists (it does not yet; an absent file means no gold).
- **Batch item and render**: the card (pt word, part of speech, level, gloss, the meaning's en and
  it words) and the cognate with its current senses, one line each, gloss and en words.
  Reuse the shared helpers of `review_batches.py` and the reservation and locking of the
  existing reviews; do not write a parallel version.
- **Labels**: `a` or `n`, optional `!`, reason after `#`; `n` needs a reason. Validation lists
  every problem at once and applies nothing, printing `NOT APPLIED`, as the other reviews do.
- **Apply**: a log row per item in `data/curated/cognate_gap_log.jsonl` (batch, pt and it lemma
  ids and texts, concept key, label, edge case, reason, model, rulebook sha); for `a`, also a
  `SenseAddition` row in `data/curated/sense_additions.jsonl` for the it lemma on the card's
  concept (`add: true`, `status: accepted`, the reason, batch, model, prompt sha), with the
  write helper `sense_additions` or `sense_review` already uses.
- **Latest row wins** per key, as in the other reviews; a later `n` on a pair that had `a`
  appends an `add: false` addition row so the addition is retracted.

## Out of scope

- The gold labels (a later step, read by the user), the pilot and the batches.
- Any change to `sense_additions` application in the build.

## Done when

- `make check` passes, with tests covering: the worklist picks only the missing-sense cognates of
  the card's part of speech, in level order; render shows the cognate's senses; parse rejects a
  bare `n` and an unknown label; apply writes the log row and, for `a`, the addition row;
  a later `n` retracts an earlier `a`.
- `make docs-build` passes with the new page.
- `cognate_gap_review_cli worklist` on the built corpus reports about 1,610 items.

## What the implementation found

- The worklist on the built corpus has 1,610 pairs, as measured in `00_start.md`; building it
  takes about 10 seconds.
- A `recheck` command (not in the plan) was added on the shared-meaning pattern: a later `n`
  that retracts an earlier `a` needs a way to serve a labelled pair again, since `serve` skips
  labelled pairs and, after a rebuild, pairs that now have the sense.
- `shared_meaning_review._choice` and `_words_line` became public (`sense_choice`,
  `words_line`) so this review reuses them; no behaviour change.
