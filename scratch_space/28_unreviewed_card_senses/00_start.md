---
status: in progress
priority: 0
description: |
  Card-sense review of the 11,055 pt drill cards that no review has checked for the meaning
  they show: the cards whose meaning has two pt words or more, off the card-sense worklist.
  By level, A1 first.
comment: |
  From the open point "Drill cards with no card-sense review" in `scratch_space/open_points.md`,
  found by `27_it_cognate_gaps`; the section leaves that file when this folder is picked up.
---

# Unreviewed card senses - start

## Original note

From `scratch_space/open_points.md`: the card-sense worklist holds the most frequent cards and
the cards whose meaning has one pt word, 7,678 lemmas. The other drill cards had their meaning's
words reviewed (the meaning review of `25_card_meaning_review`), but never whether the card
shows the right sense. The user asked for a plan on 2026-12-25.

## Analysis

Measured on the 0.14.0 build (2026-12-25), read-only: 11,055 of the 18,628 pt drill cards
(`meaning_review.drill_cards`) are neither on the card-sense worklist nor gold.

| Level | Cards | Batches of 200 |
| ----- | ----: | -------------: |
| A1    |   246 |  2 |
| A2    |   383 |  2 |
| B1    |   774 |  4 |
| B2    | 1,866 | 10 |
| C1    | 3,489 | 18 |
| C2    | 4,297 | 22 |
| All   | 11,055 | 58 |

Evidence that they need it: the cognate-gap review met 40 pt cards showing a wrong meaning, and
36 of them were in this set; their re-check (`m0012` to `m0014`) pinned 22, dropped 23 wrong
links and added 11 meanings out of 39 cards. Those were picked because they looked wrong, so
the rate on the whole set is lower; the one-word cards of `25_card_meaning_review` give a
better guess: about 454 pins, 380 additions and 299 drops out of 7,295, so roughly one card in
six to eight changes.

## Approach

The existing card-sense review, unchanged: the `sense-review` skill and rulebook
`docs/guides/sense_review.md`, batches of 200 with hidden gold, sonnet at high effort.

- **Worklist**: the 11,055 lemma ids in level order (A1 first, then by frequency within a
  level), written to a keys file by a read-only query and appended with
  `sense_review_cli worklist-add --language pt --keys <file>`; batches then come from `serve`.
- **Ids**: `s0043` onward, after the last `s` batch of `25_card_meaning_review`.
- **Reading**: as in folder 25, the reports and every flagged item; the gold agreement per batch;
  a sample of the pins and additions read by the main session per wave.
- **Rebuild and release** at the end, or after each level when stopping there.

## Cost

Folder 25 measured a full 5-hour window at about 62 batches, and about 13 weekly points per
window. 58 batches are about one window and 12 weekly points for the whole set; A1 to B1 (8
batches) about 2 weekly points.

## Decisions

- A1 first, then A2, B1, B2, C1, C2 (Q1); all of them, a commit per level (Q2).
- The worklist from a one-off query and `worklist-add` (Q3); no second review (Q4).

## Open questions

- Q1: Order by level?
  - a. A1 first, up to C2: the most-seen cards first, so a stop leaves the cards learners meet.
  - b. C1 first, as folder 25 did.
  - Recommended: a, because these cards are drilled from A1, and folder 25 went C1 first only
    because its two worklists were already ordered that way.
  - ANS: a (the user took every recommendation and said to run it, 2026-12-25).
- Q2: How far?
  - a. All 11,055 (58 batches, about 12 weekly points).
  - b. A1 to B2 (3,269 cards, 18 batches), C1 and C2 later.
  - Recommended: a, run level by level with a commit per level, so any level is a clean stop.
  - ANS: a.
- Q3: The worklist: a one-off query plus `worklist-add`, or a builder in `sense_review`
  (like `build_sole_meaning_worklist`) for the drill cards off the worklist?
  - a. One-off query, recorded in the phase sub-plan.
  - b. A builder with a test, `worklist --rest` on the CLI.
  - Recommended: a, because `worklist-add` already exists and the set is built once; a builder
    is only worth it if new drill cards keep appearing off the worklist.
  - ANS: a.
- Q4: A second review on a sample, to measure agreement (`recheck --shadow`, then `agreement`)?
  - a. Yes, one batch of 200 at A1 or A2.
  - b. No, the hidden gold is enough.
  - Recommended: b, since the rulebook and tooling are unchanged since folder 25 (gold 98/104) and
    a second review doubles the cost of the batch it shadows.
  - ANS: b.
