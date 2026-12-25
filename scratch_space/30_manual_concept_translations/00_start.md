---
status: in progress
priority: 0
description: |
  The 90 manual concepts (modal verbs, closed-class words, and the 24 everyday pt meanings
  added in 29_card_sense_leftovers) have only en and pt members. Add their it words, so pt
  cards show it translations and it gets cards on them (es and fr left open, Q1).
---

# Translations for the manual concepts

## The idea

Found while closing `29_card_sense_leftovers`: the new concepts' pt cards (*pichar* "spray
graffiti", *gabarito* "answer key") show no it translation. The same holds for the 66 older
manual concepts (`14_number_modal_words`: *pode* "can", *eu* "I", *de* "of"). Parked in
`scratch_space/open_points.md` as "Manual concepts with no it, es or fr members", then picked
up straight away.

## Current state

- 90 manual concepts in `data/curated/concept_additions.jsonl` (66 from `14_number_modal_words`,
  24 from `29_card_sense_leftovers`). All 90 have en and pt members; none has an it, es or fr
  member (checked on the 0.16.0 corpus).
- The corpus has it 41,749, es 36,482, fr 51,433 lemmas, so all three are real card languages.
- A `SenseAddition` links a word of any language to a concept and creates the lemma when the
  corpus lacks it (its part of speech from the concept's lexfile, the function-word classes
  included). `sense_review_cli add` writes one, and always pins it as the word's card too.
- The pin is right for some words and wrong for others. it *potere*, es *poder* and fr
  *pouvoir* exist today as the noun "power", while their everyday meaning is the modal "can",
  so they want the pin (checked: all three are A1 noun cards today). An it word whose everyday
  meaning is something else keeps its card and only gains the link.
- The it, es and fr function words have no lemma at all (*io*, *yo*, *je*, *di* have no card),
  since WordNet has no closed-class words; the additions create them.

## Proposed approach

1. **Code: `sense_review_cli add --no-pin`**: write the `SenseAddition` without the `BestSense`
   row, like the `--retract` path does. One test.
2. **Review**: one it subagent batch (Q1: it only; es and fr stay open), given the 90
   concepts (en gloss, en members, pt members). For each concept it names the words the language uses for it:
   the base form only (*potere*, not *può*), none when the language has no word (a
   Brazilian drum may have no it word beyond the loan). For each word it says `pin` when the
   concept is the word's everyday meaning (new words are always `pin`, since the link is their
   only sense), `link` otherwise. Output a TSV in this folder; the batch runs nothing.
3. **My review** of the TSV: closed-class words read word by word, the rest sampled.
4. **Apply** with a loop over the TSV: `sense_review_cli add`, with `--no-pin` on `link` rows.
5. Rebuild, gate, spot-check (pt cards show it translations; it cards on the new words);
   CHANGELOG 0.17.0.

## Open questions

- Q1: Languages: it, es and fr, or it only (the language pt learners know besides en)?
  - a. it, es, fr.
  - b. it only.
  - Recommended: a, because all three are full card languages and the cost per language is one
    batch.
  - ANS: b - it only.
- Q2: How does an addition skip the pin?
  - a. A `--no-pin` flag on `sense_review_cli add`.
  - b. A new `sense_review_cli translate` command that reads the TSV and writes the rows.
  - Recommended: a, because it is a few lines beside `--retract`, and a loop in the shell reads
    the TSV.
  - ANS: a - `--no-pin` on `sense_review_cli add`.
- Q3: Who reads the TSVs before they apply?
  - a. I do: every closed-class row, a sample of the rest; you see the counts and the calls I
    changed.
  - b. You read every row, as you did for the concept proposals.
  - Recommended: a, because these are translations of known meanings, not new meanings, which is
    the kind of call the earlier reviews left to me.
  - ANS: a - I read every closed-class row and a sample of the rest.
- Q4: Release: 0.17.0 when done, as before?
  - a. 0.17.0.
  - b. Leave it on the branch.
  - Recommended: a.
  - ANS: a - 0.17.0 when done.
