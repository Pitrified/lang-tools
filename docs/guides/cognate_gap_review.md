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
- **A sibling word is `n`.** The look-alike is sometimes a relative of the right word, not the
  word: the science and its practitioner (it *biologo* on "biology"), the act and the person
  (it *collaborazione* on "collaborator"), the noun and its adjective (it *competente* on
  "competence"). Label `n` and name the right word (`n # biologia`).
- **A near sense already there does not block an `a`.** When the cognate already has a sense
  close to the card's meaning, ask the same question: if Italian uses the cognate for the card's
  meaning as written, `a`; the extra link is harmless.
- **A pronominal or fixed construction counts.** A cognate used for the meaning only as a
  reflexive (it *accamparsi*, to camp) or with a fixed preposition (it *abusare di*) is `a`:
  the learner meets that word.
- **Formal and literary Italian are still Italian; archaic is not.** A cognate that Italian uses
  for this meaning only in formal, bureaucratic or literary writing still read today, when speech
  uses another word, is `a!`. A use found only in old texts or in the Bible is `n`
  (it *arca* for a storage chest).
- **Judge the gloss when the part of speech disagrees.** When the card's part of speech and its
  gloss disagree (a noun card glossed as an adjective), judge the meaning the gloss describes.
- **Gender and number.** A feminine or plural pt card is judged by its meaning, and the cognate
  by its lemma: when Italian says the feminine with another word (pt *autora*, it *autrice*,
  not *autore*), label `n` and name it.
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
