---
status: done
---

# Phase 1 - the worklist

## Plan

- A read-only query: the cards of `meaning_review.drill_cards` neither on
  `data/curated/sense_worklist.jsonl` nor in the gold, sorted by level (A1, A2, B1, B2, C1, C2)
  and then by sense frequency, highest first; their lemma ids to
  `data/work/sense_review/keys_28_pt.txt`.
- `sense_review_cli worklist-add --language pt --keys data/work/sense_review/keys_28_pt.txt`.

## Done when

- `sense_review_cli status` counts the appended cards.

## What the implementation found

- 655 of the 11,055 already had a best-sense row (false-friend meaning pins, the cognate-gap
  re-check, hand corrections), so `serve` skips them: 10,400 left.
