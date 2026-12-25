---
status: in progress
priority: 0
description: |
  Clear the small review open points that the existing review tools already cover: en leads that
  are a generic verb, the meanings the 0.13.0 rebuild brought onto the meaning worklist, the full
  false friends that share the main meaning, the look-alikes whose main meaning is a rare sense,
  and the wrong note on pt *bruto* / it *bruto*.
comment: |
  Picked by the main session on 2026-12-25 at the user's "pick a bunch of reviews we need to do,
  do them", with about an hour of a 5-hour window left.
---

# Review backlog - start

## Original note

"Pick a bunch of reviews we need to do, do them", with an hour left in the 5-hour window and
a 2x usage promotion.

## The pick

From `scratch_space/open_points.md`, the points a review skill can run without a new rulebook:

- **Translations led by a generic en verb.** `build_lead_worklist` now also picks meanings led by
  one of `GENERIC_VERBS` (*have*, *get*, *make*, ...), and `docs/guides/meaning_review.md` has a
  lead rule for them. The rebuilt lead worklist has 61 meanings not yet reviewed: batch `l0005`.
- **Meanings new to the meaning worklist.** The rebuilt worklist holds 6,987 meanings, 278 of
  them never reviewed: meanings that the 0.13.0 build gave a second pt word. Batches `w0080` to
  `w0082`.
- **Full false friends that share the main meaning**, and the *bruto* note: re-check `r0012`.
  Of the 24 pairs, 14 were served; 10 already have a row under the current look-alike rulebook
  hash, and `recheck` skips those by design (*manta*, *cola*, *taco*, *reclamar*, *craque*,
  *divertido*, *rumor*, *pasta*, *elenco*, *largo*).
- **Look-alikes whose main meaning is a rare sense**: re-check `f9001`, 8 of the 14 words.
  it *controllore*, *indiretto*, *persa*, *prestazione*, *sigillo* and *tremendo* have no label in
  the false-friend meaning review (they are look-alikes of partial pairs, off its worklist), so
  its re-check refuses them.

Left out: the it cognates missing from a card's meaning (1,350 cards), which needs a rulebook of
its own first.

## Open questions

None yet.
