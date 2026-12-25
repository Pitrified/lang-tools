---
status: in progress
priority: 0
description: |
  A pt card lists its it cognate as a look-alike, but often the cognate has no sense on the
  card's meaning, so it is never offered as a translation. A review adds the real gaps as sense
  additions, with a rulebook of its own.
depends_on: [26_review_backlog]
comment: |
  From the open point "it cognate missing from the card's meaning" in
  `scratch_space/open_points.md`; spun off from `26_review_backlog` at the user's pick on
  2026-12-25. The section leaves `open_points.md` when this folder is picked up.
---

# it cognate gaps - start

## Original note

From `scratch_space/open_points.md`, "it cognate missing from the card's meaning":
pt *carreira* lists it *carriera* as a cognate, but the meaning "the particular occupation for
which you are trained" has only *vocazione*, so *carriera* is never offered as a translation.
Some are right (*perversão* / *perversità*), some are gaps (*época* / *epoca*, *operar* /
*operare*, *restaurar* / *restaurare*, *maestria* / *maestria*).
The fix is a review that adds the real gaps through `sense_additions.jsonl`, with its own
rulebook.

## Measurement

On the rebuilt corpus of `26_review_backlog` (2026-12-25), read-only, with
`meaning_review.drill_cards` (18,628 pt drill cards) and the `cognate` look-alike edges to it
words of the card's part of speech:

- 3,554 cards have such a cognate;
- for 1,610 of them (1,554 pt words) the cognate has no sense on the card's meaning;
- by level: C1 541, B2 421, C2 356, B1 186, A2 79, A1 27;
- every one of those cognates has at least one sense elsewhere, so the review chooses between
  meanings; it never has to invent one.

A random 25 of the 1,610, judged by the main session:

- real gaps, about 13: *insistente* "repetitive and persistent", *fertile* "intellectually
  productive", *repentino*, *elaborare* "work out", *lamina* on a blade, *monte* on a hill,
  *modellare*, *unione*, *correggere*, *attrito* "conflict", *filamento*, *elettrocardiogramma*,
  *conseguire* "attain success";
- not this meaning, about 10: *canale* on "pipe", *nota* on a school grade, *proposizione* on
  "proposal" (it: a clause), *enfasi* on a syllable's stress, *concorrente* on "competition"
  (a competitor; *concorrenza* is already there), *torrente* on a volley of fire,
  *originariamente* on "before now", *impreciso* on "ambiguous", *approfondire* "come to
  understand", *fiasco* on "an embarrassing mistake";
- in between: *conveniente* "suitable" (it mostly "cheap, worth it").

So about half are gaps: judgement per item, not a rule.
The sample also shows card meanings that look wrong for the pt word (*torrente* on a volley of
gunfire); that is the card-sense review's question, not this one.

## Approach

One review on the pattern of the existing ones (`shared_meaning_review` is the nearest):
a worklist from the drill cards, batches served by a CLI, labels applied as rows, a skill, a
rulebook in `docs/guides/` whose hash goes on every row.

- **The item**: one (pt card, it cognate) pair: the card's meaning (gloss, en words, it words),
  and the cognate's current senses with their glosses, so the reviewer sees what it means now.
- **The labels**: `a` adds the cognate to the card's meaning (a `SenseAddition` row for the it
  lemma and the card's concept); `n` writes nothing but the log row. The draft rules are in
  [`01_rulebook.md`](01_rulebook.md).
- **Order**: by level like `25_card_meaning_review`, so a stop part-way leaves the most-seen cards
  done.
- **Size**: 1,610 items, 16 batches of 100; at the measured rate (about 1.2 session points per
  100-item batch) about 20 session points and 3 weekly points.

## Decisions

- Worklist: it cognates only, ordered by level (Q1).
- An added cognate takes its place in the meaning's it words by frequency (Q2).
- The pilot measures how many it words change their best sense (Q3).
- Gold: the 25 sample pairs, labelled by the main session and read by the user (Q4).
- The rulebook in [`01_rulebook.md`](01_rulebook.md) is accepted as drafted (Q5).

## Open questions

- Q1: Which items go on the worklist?
  - a. Cognates only (1,610), as measured.
  - b. Also `partial` false friends, whose shared sense may be missing the same way.
  - Recommended: a, because a partial pair's shared sense is what the shared-meaning review
    already judged, and mixing the two muddles the rule.
  - ANS: a (the user took every recommendation, 2026-12-25).
- Q2: Where does an added it word go in the card's it list?
  The build orders a meaning's words by frequency, so a frequent cognate (*carriera*) would lead
  the card's it words, ahead of the word WordNet gave (*vocazione*).
  - a. Leave the frequency order: a common cognate leading is mostly right.
  - b. Add it last (a pin or a lower frequency on the added sense).
  - Recommended: a, because the cognate is usually the common word, and the lead review can
    reorder the exceptions later.
  - ANS: a.
- Q3: An added sense can change the it word's own best sense, when its frequency estimate on the
  new meaning is the highest (the best sense is the pin, else the highest frequency).
  Check that on the pilot, or accept it?
  - a. Measure it on the pilot: count it words whose best sense moved.
  - b. Accept it: no it cards are drilled today.
  - Recommended: a, because it costs one query and the it cards may be drilled later.
  - ANS: a; the pilot counts it words whose best sense moved.
- Q4: A gold set to measure the reviewers against?
  - a. The 25 of the sample above, labelled by the user (or by the main session, then read by
    the user), hidden in batches like the other reviews' gold.
  - b. No gold; read every `a` of the pilot by hand.
  - Recommended: a, because every other review has gold and this one's errors (a wrong `a`)
    write rows that change cards.
  - ANS: a; the main session labels the 25, the user reads them before they become gold.
- Q5: The rulebook draft in [`01_rulebook.md`](01_rulebook.md): accept, edit, or rewrite?
  It moves to `docs/guides/cognate_gap_review.md` when accepted.
  - ANS: accepted as drafted. It moves to `docs/guides/cognate_gap_review.md` with the tooling, since it names the module, CLI and skill that phase writes.
