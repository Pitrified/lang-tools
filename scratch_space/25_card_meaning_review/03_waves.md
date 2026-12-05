---
status: done
---

# Phase 3 - The waves, by level

## Overview

The rest of the scope, level by level (C1, C2, then B2 down to A1), both kinds per level, until the budget
rule of Q2 stops it. Context: [`00_start.md`](00_start.md) (Q1, Q2, Q4).

## Plan

1. Per level: the meaning batches and the card-sense batches, a few subagents at a time.
2. After each wave: a hand-read sample, the gold agreement, `status`; a commit of the labels
   and curated rows; a log line with the counts and the batches run.
3. A stop by the session limit resumes from the timer (about 16:03 and 21:03) at the next
   unapplied batch; a served batch left unapplied is labelled again by the same id.
4. The stop rule (Q2): phase 4 starts by about 20:15, or when the estimated weekly use reaches 30
   of the 36 points left (about 0.3 a batch, logged per wave); no new batch after 21:40.
5. On the budget stop, what is left goes back to `scratch_space/open_points.md` with the counts.

## Done when

- The scope of Q1 is reviewed, or the budget rule stopped it and the rest is parked.

## What the implementation found

- The whole scope fit in the budget: 7,527 of 7,527 meanings and 7,678 of 7,678 one-word cards,
  in 85 meaning batches (re-checks `w9004` to `w9006` included) and 53 card-sense batches. The
  5-hour limit stopped one wave mid-run; the timer resumed the stopped agents on their batches.
- Card-sense gold agreement 98/104. Two misses repeat and point at rulebook wording, left for a
  later change since the hash is on every row: *um* (pinned the article "a", the gold wants
  "one") and *homens* (removed as a "wrong link" plural, where the inflected-form rule links it to
  "man" with a form note).
- Medium effort read like high on both kinds (about one batch in four).
- Hand fixes by the main session: the re-checks, Erevan linked from a notes line, *linguado*
  "French kiss" restored (regional sense), and the anglicisms *realizar* "realize" and
  *instância* "instance" kept as common pt-BR uses.
