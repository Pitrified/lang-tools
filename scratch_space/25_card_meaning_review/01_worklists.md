---
status: draft
---

# Phase 1 - Level-ordered worklists

## Overview

Both worklists in level order (C1, C2, then B2 down to A1), holding only this folder's scope.
Context: [`00_start.md`](00_start.md) (Q3).

## Plan

1. `meaning_review.build_member_worklist`: order by the lowest level of the meaning's cards (C1, C2, B2, B1, A2, A1),
   then concept key; `meaning_review_cli worklist` rewrites `meaning_review_members.jsonl`.
   The reviewed meanings stay reviewed (the log is keyed by concept), and `serve` skips them.
2. `sense_review`: a worklist of the pt drill cards whose meaning has one pt word, level (same order) then
   frequency order, replacing the pt part of `data/curated/sense_worklist.jsonl` (Q3), through
   a `worklist --sole-meaning` option or its own command, whichever fits the CLI.
3. Tests for both orders; the docs (`docs/guides/meaning_review.md`,
   `docs/guides/sense_review.md`) say what each worklist holds.
4. The two open points leave `scratch_space/open_points.md`.

## Done when

- `make check` passes; `status` of both CLIs shows the counts in `00_start.md` (to within a
  rebuild's drift), and the first served batch of each is C1.
