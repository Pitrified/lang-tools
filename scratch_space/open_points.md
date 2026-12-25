# Open points

Known problems with no plan folder yet, one section each.
To work on one, open a numbered folder for it, start its `00_start.md` from the section,
and remove the section here.
A new point gets a section: what is wrong, how big, and where it was found.
Problems whose fix is lang-tutor code are in lang-tutor's `scratch_space/open_points.md`.

## pt *pêlo* / *pelo* homograph

The corpus keeps the old spelling *pêlo* "hair", since respelt it would be the closed-class
*pelo* "by the".
Two reviewed look-alike rows on *pelos* (it *pelo* "hair", *peloso*) were reviewed for "hairs",
which this corpus spells *pêlos*, so they now sit on the contraction "by the".
Found in `14_number_modal_words/07_closed_class_concepts.md` and `06_spelling.md`;
the spelling rule is in `docs/library/lexicon.md`.

## Doubtful base picks for three pt forms

From a read of 100 of a 500 sample of the inflected forms the build adds:
*virei* (the future of *vir*; in speech mostly *virar* "I turned"),
*obvio* (a misspelling of *óbvio*, read as *obviar*),
*rebelo* (mostly a name).
Found in `15_inflection_model/02_build_stage.md`.

## Wrong glosses inherited from the base's card

A form shows its base's card by design, so a wrong card on the base shows on its forms too.
Three seen in the same read: *gorduras* "soil, dirt", *troncos* "belly", *pintadas* "paved".
A card review of the bases fixes both.
Found in `15_inflection_model/02_build_stage.md`.

## pt forms that are also English words or names

Kept on purpose, with no filter, since forms are out of drills by default:
183 forms as frequent in English as in Portuguese (*to*, *for*, *some*, *times*, *classes*),
most of them real pt forms, with *to* and *does* noise;
140 forms that kaikki also lists as names (*gomes*, *castro*, *domingos*, *irão*), most of them
real forms too.
Worth a look only if forms come back into drills or word lists.
Found in `15_inflection_model/01_form_table.md`.

## Mapping new lemmas into the corpus

The phase-8 maintenance loop (worklist, proposer, reviewed JSONL, curated build input) was
meant to also map new lemmas: a word that is not in OMW (a learner's lookup, a frequency-list
form, an LLM-generated lemma) gets proposed concept links, reviewed before the build applies
them.
Deferred because nothing feeds new lemmas in yet, so there is no worklist to run;
pick it up when a source appears.
It would also cover the OMW coverage holes the look-alike measurements hit: en *parents*,
es *embarazada* and *constipado*, and pt *eventualmente* are absent.
Found in `09_concept_model/08_maintenance.md`, Decisions, item 1.

## Merge on re-ingestion

The corpus is built from pinned sources plus the committed curated inputs under
`data/curated/`, so a rebuild reproduces curated state.
What does not exist is a merge for when an upstream source changes, such as a new OMW
release or re-sourcing pt from upstream own-pt for licensing: it would diff the new machine
output against the old baseline and re-check the curated rows that went stale.
The per-row `source` tag and the build manifest were kept as the seam for it.
Found in `09_concept_model/05_ingestion.md`, "Deferred: re-ingestion merge".

## `derivation` and `pertainym` relations

OMW-en carries 74,708 derivation and 8,023 pertainym links (*happy* -> *happiness*,
*atomic* -> *atom*).
The relations phase left them out: they are English-only, sense-level morphology, and nothing
consumed them.
They would matter for a word-family feature ("words built from *feliz*"), or as a signal for
telling a derivational relative from a false friend.
Found in `09_concept_model/07_relations.md`, Decisions, item 3, and Out of scope.

## More example sentences for pt, es, fr

OMW has example sentences for en (about 33k concepts) and it (about 1.4k) only.
10 hand-written rows in `data/curated/example_sentences.jsonl` proved the path, with
`CardQuery.example_mentions_lemma` keeping each one to the lemma it uses;
sentence reconstruction works, but has only 3 or 4 sentences per language.
Two ways to scale it:
an LLM job on the maintenance loop (an A1 to B1 worklist, one sentence per lemma,
sample-measured and approved before a paid run),
or Tatoeba (CC-BY, already staged), the sourced alternative.
Found in `09_concept_model/09_sample_and_consumer.md`, Q1.
lang-tutor has a written plan for it, deferred on 2026-11-03:
its `scratch_space/03_ui_followups/04_sentences.md`.

## pt glosses for the concepts own-pt added

With pt from OpenWordnet-PT, pt words are linked to 8,868 concepts that have no pt gloss
(of 52,706 pt concepts): the gloss backfill covered the concepts omw-pt had.
Cards show the en gloss by default, so a learner sees the gap only with a pt gloss language.
The fix is a run of the existing gloss backfill job over those concepts; the 2026-10 run wrote
174,315 glosses for about $1.87, so this is on the order of $0.10, to be measured on a sample.
Found in `18_licensing/01_own_pt.md`, parked by `18_licensing/00_start.md` Q12.

## Plan references in `src/`

`src/` holds about 165 "phase N" mentions in 44 files (docstrings, comments, a log message),
such as "(phase 7)" or "phase 5.55 Q4". The plan convention keeps plan ids out of code, and
`plans.py check --citations` does not match this form, so they were never flagged.
The fix: point each at the doc whose topic it is, or drop it, file by file; and teach the
check the "phase N" form so new ones are caught.
Found in `18_licensing/02_license_files.md`, parked by `18_licensing/00_start.md` Q15.

## Drill cards with no card-sense review

The card-sense worklist holds the most frequent cards and the cards whose meaning has one pt
word: 7,678 lemmas. The other drill cards, whose meaning has two pt words or more, had their
meaning's words reviewed (meaning review) but never whether the card shows the right sense.
On the rebuild of `27_it_cognate_gaps` (2026-12-25), 11,055 of the 18,628 pt drill cards
(`meaning_review.drill_cards`) are in that state: A1 246, A2 383, B1 774, B2 1,866, C1 3,489,
C2 4,297. The cognate-gap review met 40 of them showing a wrong meaning (pt *ponderado* on
"ponderous", *sesta* on "doze").
A fix is a card-sense review of them by level, A1 first: `sense_review_cli worklist-add` appends
lemma ids to the worklist, and `serve` or `recheck` then serves them; about 111 batches.

## Bad it lemmas met by the cognate-gap review

The cognate-gap review of `27_it_cognate_gaps` met it *sufficente* (a misspelling of
*sufficiente*), it *numeri* (a plural stored as a lemma) and it *alcool* beside *alcol*.
A fix is a drop through the meaning review's tools, or a check of how many such it lemmas there
are.
(The 40 pt card meanings the same review flagged as wrong were re-checked in `m0012` to `m0014`.)

## Plain cognates the look-alike generator misses

The look-alike candidates are found by spelling only, tuned for traps, and many plain cognates
of a card's own translation are never candidates, so they carry no `cognate` edge:
pt *dezembro* / en *December*, *acesso* / *access*, *coragem* / *courage*, *semana* / it
*settimana*, *saúde* / *salute*, *pouco* / *poco*, *ouro* / *oro*.
Causes seen in `lookalikes.find_candidates` and `cognate_key`: the block join compares only keys
that share their first two letters, and en hard *c* becomes *k*, so *aces* and *akces* never
meet; *coragem* / *courage* (0.57) and *saúde* / *salute* (0.60) are under the 0.65 threshold;
*acesso* got *ace*, *cease*, *aceto* instead, all rejected.
How big: in acerta's shipped asset (lang-tools `v0.10.1`), an 8-pair C2 round holds about 2.3 en
and 2.9 it pairs whose pt word and right word have a folded spelling ratio of 0.7 or more, and
2.0 en / 2.4 it of those have no look-alike at all.
A likely fix: a pt word and a translation that share the word's best concept and look alike are
a cognate by construction, so they could become edges with no review.
acerta works around it on its side with a spelling check on the shown pair
(acerta-word-drills `plans/03_false_friend_rounds`).
Found on 2026-11-23 from the user's play at C2.

## Look-alikes whose main meaning is a rare sense

The shared-meaning review labelled 15 false-friend pairs `w`: the look-alike's best sense, which
`LookalikeHint.means` shows, is not what it mainly means.
The false-friend meaning re-check `f9001` (in `26_review_backlog`) pinned the main sense of
en *post*, it *mensa*, *quinta*, *terza*, *sesta*, kept it *matricola*, and found the main meaning
missing from WordNet for it *redazione* (newsroom, editorial staff) and *tratto* (a stretch);
those two need a sense addition.
Left: it *controllore*, *persa*, *prestazione*, *sigillo*, *tremendo*, which that
review never labelled (look-alikes of partial pairs, off its worklist), so its re-check refuses
them; a fix is a best-sense pin through another path, or widening the worklist.
it *indiretto* moved to "indirect" on its own, when the cognate-gap review gave it that sense.

## Full false friends that share the main meaning

The shared-meaning review labelled 24 `full` pairs `s`: the pt word is used for the look-alike's
main meaning, which the look-alike rulebook says a full pair never is.
The look-alike re-check `r0012` (in `26_review_backlog`) re-labelled 14 of them (6 moved to
partial: *sorte*, *falta*, *confiança*, *cartão*, *outdoor* twice).
Left: 10 pairs whose latest row is already under the current rulebook hash, which `recheck`
skips by design: *manta* / *manto*, *cola* / *cola*, *taco* / *tacco*, *reclamar* / *reclaim*,
*craque* / *crack*, *divertido* / *diverted*, *rumor* / *rumore*, *pasta* / *pasta*,
*elenco* / *elenco*, *largo* / *large*.
A fix is a `--force` on `recheck`, or leaving them, since they were judged under the same rules.

## pt *côco* in the pre-1971 spelling

The coconut meanings are linked only to *côco*, the spelling before the 1971 reform; the
corpus has no *coco* lemma, so the card shows the old spelling (C1).
Unlike *pêlo* / *pelo*, there is no homograph to protect (*cocô* "droppings" is its own lemma).
A fix is a respelling in the build's spelling stage, or a sense addition for *coco* and a drop
of *côco*; other pre-1971 circumflexes may be in the same state.
Found by the card-sense review batch s0015 in `25_card_meaning_review`.

## Two card-sense rules that reviewers misread

The card-sense gold misses of `25_card_meaning_review` repeat on two items:
pt *um* (pinned the article "a", the gold wants "one"; the rule on grammatical words says pin
"one") and pt *homens* (removed with `x` as a "wrong link" plural, where the inflected-form rule
links it to "man" with a form note).
The "wrong link" rule names *homens* as a cause of a wrong link, which reads as "drop the word".
A fix is a rewording in `docs/guides/sense_review.md`, a deliberate rulebook change since its hash
is on every row. Gold labels write nothing, so the corpus is unaffected.
Found in `25_card_meaning_review/03_waves.md`.
