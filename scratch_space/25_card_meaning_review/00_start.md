---
status: in progress
priority: 1
description: |
  Review the card meanings no review has read: the pt words of the 5,954 card meanings with two
  pt words or more (meaning review), and the 7,293 cards whose meaning has only them as pt word
  (card-sense review), from C1, in one unattended run within the rest of this week's usage.
comment: |
  Two open points of `scratch_space/open_points.md`, "Unreviewed card meanings" and "Card
  meanings with one pt word"; they leave that file on this branch.
---

# Card meaning review - start

## Original note

The user, 2026-12-05, on the two open points: "Can these be done in the same pass?", then "Just
one folder for the two passes, whether together or separate, it's the same. Pick the best one."
The run is unattended: the user is on a 12-hour flight, with a timer that resumes the session
if a usage limit stops it. Usage at the start: session 5% (window ends 16:00), week 63% (resets
this evening).

## Current state

Counts on the current corpus (2026-12-05, read-only, drill cards as `meaning_review.drill_cards`
picks them: 19,414 cards on 15,206 meanings), by the lowest level of the meaning's cards:

| | A1 | A2 | B1 | B2 | C1 | C2 | all |
| -- | -- | -- | -- | -- | -- | -- | -- |
| Meanings with 2+ pt words, not yet meaning-reviewed | 151 | 213 | 438 | 979 | 1,864 | 2,309 | 5,954 |
| Meanings with one pt word | 143 | 128 | 224 | 717 | 1,835 | 4,632 | 7,679 |
| of which the card is already sense-reviewed | 130 | 74 | 78 | 91 | 13 | 0 | 386 |

So 7,293 one-word cards are left, 839 of them A1 to B2.
The open points said 6,038 and 7,512; the rebuilds since moved the counts.

- Meaning review (`docs/guides/meaning_review.md`, `meaning_review_cli`, skill
  `meaning-review`): batches of 100 meanings, labels `k` / `f <base>` / `d` per pt word. 1,705
  meanings reviewed in `22_meaning_members` (`w0001` to `w0018`, re-checks `w9001` to `w9003`).
  Its worklist `data/work/meaning_review_members.jsonl` is in concept-key order.
  Measured cost: about 2.2 session points a batch, 19 weekly points for 61 batches.
- Card-sense review (`docs/guides/sense_review.md`, `sense_review_cli`, skill `sense-review`):
  batches of 200 cards, labels `k` / `pK` / `dK` / `x` / `aKEY` per card, with every sense in
  view and hidden gold (agreement so far 26/29). Its worklist
  `data/curated/sense_worklist.jsonl` is the 7,842 most frequent pt single-word cards in
  frequency order, 1,071 reviewed; `serve` takes the next unreviewed by rank.

## The approach

Two passes in one folder, each item to the review that asks its question: a meaning with two pt
words or more to a meaning batch (which words belong), a meaning with one pt word to a
card-sense batch (is this the right meaning for this word, with its other senses in view).
A merged format was weighed and not taken: a new rulebook and gold set, and longer items for
every card.

Both worklists go in level order, C1 first, then C2, then B2 down to A1 (Q1), so a run stopped by the budget leaves the levels played done first.
The waves go level by level, both kinds per level.

## Budget

At about 2.2 session points a meaning batch and an estimated 3 a card-sense batch (the pilot
measures it), the whole is about 60 meaning batches (130 session points) and 37 card-sense
batches (110), about 240 session points, about three 5-hour windows, and about 35 weekly
points. A1 to B2 alone is about 18 meaning and 5 card-sense batches, about 55 session points.

## Open questions

- Q1: The scope?
  - a. Everything, level by level, until the budget rule of Q2 stops it; what is left goes back
    to `open_points.md` with the counts.
  - b. A1 to B2 only (1,781 meanings and 839 cards, about 55 session points).
  - c. A1 to C1.
  - Recommended: a, because the order makes any stop point a clean one, and you play C1 and C2,
    where most of the unreviewed meanings are.
  - ANS: C1 first (the user, 2026-12-05: "focus on c1 to start with"). Then C2, the other level the user plays, then B2 down to A1, as far as Q2 allows.
- Q2: The budget rule for the unattended run?
  - a. Run until done; when a limit stops the session, the timer resumes it. After the weekly
    reset this evening, stop once the new week reaches 30%.
  - b. No weekly cap: run until done or the flight ends.
  - c. Stop at this week's end, whatever is done.
  - Recommended: a, because this week's 37 points are free to spend before the reset, and a cap
    on the new week keeps most of it for you. I cannot read the usage meter myself, so the cap
    is estimated from batch counts (about 0.3 weekly points a batch) and logged.
  - ANS: this week only (the user, 2026-12-05): sessions end at 16:00 and 21:00, the week at 22:00, with 36 weekly points left. No spending in the new week. Phase 4 starts by about 20:15, or earlier when the estimated weekly use reaches 30 of the 36; no new batch after 21:40.
- Q3: The card-sense worklist?
  - a. Replace the pt part of `data/curated/sense_worklist.jsonl` with the one-word-meaning cards,
    level then frequency order; the 1,071 reviewed stay reviewed (their pins are in
    `best_senses.jsonl`), and the old list stays in git history.
  - b. Append them after the current 7,842 (the next serves would first take the 6,771
    unreviewed cards whose meanings the meaning review reads).
  - Recommended: a, because `serve` takes the next unreviewed by rank, and b would spend the run on
    cards outside the scope.
  - ANS: a (the user, 2026-12-05).
- Q4: Unattended quality calls?
  - a. As in `22_meaning_members`: a pilot of 2 meaning and 2 card-sense batches (about 600 items),
    my hand-read of every `d`, `x`, `a` and a sample of `k`; a rulebook fix plus a re-check batch
    when one error repeats, logged with the reason; then the waves, each with a hand-read sample.
  - b. As a, but stop after the pilot if the rulebook needs a change, until you are back.
  - Recommended: a, because the earlier fixes of this kind (silent consonants, near words) were
    clear-cut and re-checked, and stopping would idle most of the flight.
  - ANS: a (the user, 2026-12-05).
- Q5: The end of the run?
  - a. Rebuild the corpus, `make check`, release commit 0.13.0 and a local tag; no merge.
  - b. Commit the labels only; the rebuild and release when you are back.
  - Recommended: a, as in folders 22 to 24; the push and the merge stay yours.
  - ANS: a (the user, 2026-12-05).
- Q6: The model?
  - a. Sonnet at high effort per batch, as in folder 24 (gold 49/50); per the audit trial about
    one batch in four at medium effort, checked like the others.
  - b. Opus at high effort.
  - Recommended: a, because Sonnet high held up on these review batches, and Opus would cost
    several times as much per batch.
  - ANS: a (the user, 2026-12-05).
