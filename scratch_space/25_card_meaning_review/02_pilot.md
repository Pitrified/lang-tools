---
status: done
---

# Phase 2 - Pilot of 600

## Overview

Two meaning batches and two card-sense batches from C1, about 600 items, before the waves.
Context: [`00_start.md`](00_start.md) (Q2, Q4, Q6).

## Plan

1. Serve and label by subagents (Sonnet, high), each following its skill; an audit record per
   run.
2. Hand-read in the main session: every `f`, `d`, `x`, `a` and `p`, and a sample of `k` per
   batch; the card-sense gold agreement.
3. A repeated error: a rulebook fix and a re-check batch of the affected labels, logged.
4. The cost per batch of each kind, which sets the budget figures for phase 3.

## Done when

- About 600 items labelled and applied; errors read and fixed; costs logged in `tracking.md`.

## What the implementation found

- Four Sonnet subagents at high effort, in parallel (`94d9b25`).
  Meaning batches w0019 (284 words: 264 k, 6 f, 14 d) and w0020 (279: 248 k, 10 f, 21 d), about
  50 s and 59k tokens each. Card-sense batches s0006 (200: 167 kept, 5 pinned, 13 senses
  dropped, 4 removed, 24 added; gold 2/2) and s0007 (200: 164, 13, 11, 1, 22; gold 2/2), about
  110 to 190 s and 70k to 84k tokens each.
- Hand-read: every f and d of both meaning batches and 24 meanings of k, all right or
  defensible (*afluente* dropped on "wealthy" is arguable). The drops are mostly pre-1990
  spellings and words naming something else; "having been paved" lost all four of its pt words,
  which OMW had linked from the wrong *made-up*.
- Card-sense, every non-k line read. Two fixes: *reitoria* was removed with `x` although the
  rectorate concept exists (linked by hand with `add`); *lingua* and *numero*, unaccented
  spellings, were given the accented word's meaning. The rulebook gained two rules (a
  misspelling is `x`, unless the spelling is itself a word; look a meaning up before an `x` on a
  real word), re-check m0011 applied them, and the two additions were retracted with `add: false`
  rows. 36 of the 7,678 worklist cards have an accented twin, most of them real words.
- The batches already applied before the rule change keep their labels; the misspelling rule
  only touches the dozen accented-twin cards, most of them C2 and below.
