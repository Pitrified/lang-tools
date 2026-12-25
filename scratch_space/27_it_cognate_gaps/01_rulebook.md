---
status: planned
---

# Phase 1 - the rulebook

## Overview

The draft of the rulebook the review labels against, for the user to read before any tooling
is written. When accepted it moves to `docs/guides/cognate_gap_review.md`, and its hash then
goes on every row.
Context: [`00_start.md`](00_start.md).

## Plan

- Accepted as drafted (`00_start.md` Q5).
- Move the text to `docs/guides/cognate_gap_review.md` and link it from the docs index, in the
  same change as the tooling it names.

## Done when

- The rulebook is in `docs/guides/cognate_gap_review.md` and `make docs-build` passes.

## Draft

The text below is the proposed page, as it would read in `docs/guides/`.

---

# Reviewing it cognates missing from a card's meaning

A pt drill card names its look-alikes in the learner's other languages, and an it cognate is
often the word an Italian speaker would use for the card: pt *carreira*, it *carriera*.
But the card's it words come from its meaning (a WordNet concept), and the cognate is often
not linked to that meaning: "the particular occupation for which you are trained" has only
it *vocazione*, so *carriera* is shown as a look-alike and never as a translation.
Sometimes that is right, because the cognate means something else here: pt *nota* on "a
school grade" is it *voto*, not *nota*.
So each pair is read by an agent following these rules, and a real gap becomes a sense
addition.

This page is the rulebook every batch is labelled against: its hash is stored on every row the
review writes, so change it deliberately.

The tooling is `lang_tools.lexicon.ingestion.cognate_gap_review` (worklist, batches,
validation) and its command line `cognate_gap_review_cli`; the agent workflow is the
`cognate-gap-review` skill under `.claude/skills/`.
An `a` label appends a row to `data/curated/sense_additions.jsonl`, which the build applies:
the it word gets a sense on the card's meaning and shows among the card's it words.

## What to decide

Each item is one pair, a pt card and its it cognate:

- the card: the pt word, its part of speech and level, the meaning's gloss, and the meaning's
  en and it words;
- the cognate: the it word, and its current meanings, one per line, with gloss and en words.
  None of them is the card's meaning; that is why the item is here.

Ask one question: **would an Italian speaker use the cognate for the card's meaning, in this
part of speech?**
Judge by Italian as spoken and written today.
The cognate's current meanings are evidence, not the answer: WordNet often lists a word under
a few meanings and misses its ordinary one.

Give every item exactly one label:

| Label | When |
| --- | --- |
| `a` | Add: the cognate is an ordinary Italian word for this meaning (it *insistente* "repetitive and persistent"; it *monte* "a local elevation of the land"; it *attrito* "a state of conflict"). |
| `n` | No: the cognate does not mean this, or only in a rare, archaic or technical use; Italian says it with another word (it *canale* is a channel, not a pipe; it *nota* is not a school grade, that is *voto*; it *proposizione* is a clause, not a proposal). |

Add `!` right after the label (`a!`, `n!`) when the item is a judgement call a human should
look at. Put a short reason after `#` on any label; `n` needs one, naming the Italian word for
the meaning when you know it (`n # a grade is "voto"`).

## Rules for the hard cases

- **Ordinary use, not the best word.** The cognate need not be the most common Italian word
  for the meaning; an ordinary use is enough (it *lamina* for a blade, beside *lama*).
  A use that only a dictionary or one trade knows is `n`.
- **Near is not the same.** A cognate whose meaning is close but different is `n`: it
  *concorrente* is a competitor, not "competition" (*concorrenza*); it *fiasco* is a failure,
  not "an embarrassing mistake" (`n!` when the two overlap).
- **The part of speech matters.** Judge the cognate in the card's part of speech: a noun card
  needs the noun use, a verb card the verb.
- **Formal Italian is still Italian.** A cognate that Italian uses for this meaning only in formal or
  bureaucratic writing, when speech uses another word, is `a!`, not `n`: it is still Italian.
- **A wrong card meaning is not this review's question.** When the card's meaning looks wrong
  for the pt word itself (pt *torrente* on "a volley of gunfire"), judge the cognate against the
  meaning shown, and add `!` with a reason saying the card looks wrong; the card-sense review
  takes it from there.
- **Already a word of the meaning.** When another spelling of the cognate is already among the
  meaning's it words, label `n` and say so.

## Label format

One line per item: the item number, the label, an optional `!`, and a reason after `#`.
Blank lines and lines starting with `#` are ignored.

```text
1 a
2 n # a grade is "voto"
3 a! # formal; speech says "ottenere"
4 n! # card meaning looks wrong for pt torrente
```
