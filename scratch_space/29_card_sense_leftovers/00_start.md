---
status: planned
priority: 0
description: |
  The calls the full card-sense pass (28_unreviewed_card_senses) left open: the 303 cards kept
  with a flag, the meanings no concept covers, a misspelling given a meaning, and acronyms
  handled unevenly.
---

# Card-sense leftovers

## The idea

The pass over every drill card (`28_unreviewed_card_senses`, released as 0.15.0) parked a few
calls in `scratch_space/open_points.md` ("Card-sense leftovers from the full drill-card pass").
Asked to work them, the first read showed they are partly a sample: the reports named about 15
words, but the labels hold 461 flagged lines, 303 of them `k!` (kept, unsure), with no reason
written on the line.

## Current state

- **Mistyped cards: already fixed.** The build's `apply_pinned_part_of_speech` stage sets a
  card's part of speech from its pinned concept, so *invertido*, *minuciosamente*,
  *revigorante*, *galopante* and *moroso* now read with their real class (checked on the
  0.15.0 corpus). Nothing to do but strike the line from the open points.
- **`k!` cards (303).** A reviewer kept the card but was unsure: most often no concept fitted
  the everyday meaning (*pichar* "coat with tar", not graffiti; *capoeira* the chicken coop, not
  the martial art; *crasso* "unrefined", not *erro crasso* "glaring"), sometimes the meaning
  was doubtful. Some have a fitting concept the reviewer missed (*crasso*: the corpus has
  "conspicuously and outrageously bad", en *egregious*, *flagrant*). Others have none
  (*chimarrão*: the corpus has only the maté plant, no drink).
- **Meanings with no concept at all.** The fix is a `ConceptAddition` row
  (`data/curated/concept_additions.jsonl`, 66 rows today, the modal verbs and closed-class
  words). `docs/library/lexicon.md` lists that file as written by hand, by a human: no CLI or
  review writes it.
- **carbohidrato** is the Spanish spelling (pt *carboidrato*, *carbo-hidrato*) and carries the
  carbohydrate meaning; by the rulebook it is `x`.
- **Acronyms.** *ies*, *bbs*, *csi* were dropped, *dpoc* (pt for COPD) and *cree* (the people and
  language) kept. The drops were a proper noun (*csi*, the TV title) or a foreign or
  institutional acronym; *dpoc* is the term pt medicine uses and *cree* a common noun in pt. On a
  second look the calls fit one line: an acronym pt speakers use as a common noun stays.

## Proposed approach

1. **Re-review the 455 flagged cards** (every lemma whose best-sense row of `s0043` to `s0094`
   has `edge_case: true`) as forced re-check batches `m0015` to `m0017` of about 152, with one
   question per card: is there a concept that fits the everyday meaning? If so, add or pin it as
   usual; if the card is right, `k`; if no concept exists, write a line to the batch notes file
   (`concept` kind: the word, the meaning, the nearest WordNet class, a gloss and the en members)
   and keep the card.
2. **Concept proposals** collected from those notes into one file in this folder, for you to
   read; the accepted ones become `ConceptAddition` rows, then `SenseAddition` rows (with a pin)
   that link the pt words to them.
3. **carbohidrato** dropped through `sense_review_cli drop`.
4. **Open points** updated: the mistyped-card line struck, the acronym line closed with the rule
   it follows.
5. Rebuild, gate, spot-check, CHANGELOG 0.16.0.

## Open questions

- Q1: Who writes the concept additions? `docs/library/lexicon.md` says the file is written by
  hand, by a human.
  - a. I collect the proposals in a file here; you read them; I write the accepted rows with a
    small script and `status: accepted`, `model: manual`, and the docs line gains "or from a
    reviewed proposal".
  - b. A new `concept_review_cli add` command writes the rows, as the other curated inputs have.
  - c. You write the rows yourself.
  - Recommended: a, because the number is small (likely 20 to 50) and a CLI for it is structure
    with no second user yet.
  - ANS: a - I collect the proposals in a file here, you read them, I write the accepted rows.
- Q2: Scope of the re-review: the 303 `k!` cards, or every flagged line (461, also the pins and
  additions marked `!`)?
  - a. The 303 `k!` only.
  - b. All 461.
  - Recommended: a, because a flagged pin or addition already changed the card toward the right
    meaning, while a `k!` card may still show a wrong one.
  - ANS: b - all flagged items (455 distinct lemmas once gold and repeat lines are set aside).
- Q3: The acronym line: write it into `docs/guides/sense_review.md` ("an acronym pt speakers use
  as a common noun stays; one that names a proper noun or is foreign is `x`"), or only close
  the open point?
  - a. Rulebook line (its hash changes, so later rows carry the new hash).
  - b. Only close the open point.
  - Recommended: b, because the pass is finished and no batches are left to apply the rule to.
  - ANS: b - only close the open point.
- Q4: Release: a 0.16.0 of its own, or batch it with the next work?
  - a. 0.16.0 when this is done.
  - b. Leave it on the branch until the next folder.
  - Recommended: a, the pattern so far, so lang-tutor can pin each content step.
  - ANS: a - 0.16.0 when done.
