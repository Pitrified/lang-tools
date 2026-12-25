# Lexicon

The `lang_tools.lexicon` package owns the canonical concept-centric lexical
model and its ingestion pipelines. Meaning is modelled as a small graph: thin
lemmas (tokens) link to language-independent concepts (synsets) through explicit
sense edges, and relations between entities live in their own decoupled edge
tables.

## The model at a glance

![Lemmas in pt, en and it link through sense edges to two concepts, bank and bench; the pt word banco has two senses, one pinned as best](data_model.svg)

A word (**lemma**) carries no meaning of its own.
A meaning (**concept**) is the same in every language and holds one gloss per language (`Concept.definitions`), its examples and its topics.
A **sense** is the edge that says "this lemma can mean this concept", and it carries the CEFR level, the frequency and the review flags (best, form note, lead).
Synonyms and translations are not stored: two lemmas share a meaning when their senses point at the same concept.
Look-alikes (cognates and false friends) are the one relation stored directly between two lemmas.
Levels and frequencies in the figure are illustrative.

A drill card (`LemmaCard`) is one lemma read through its best sense:

- **Sense**: the one a review pinned (`is_best`), else the most frequent.
- **Gloss**: the concept's gloss in the query's gloss language (en by default).
- **Level and frequency**: from the sense, so the bench sense of *banco* has its own level.
- **Translations**: the other lemmas whose senses point at the same concept, the lead word first, inflected forms left out.
- **Topics and examples**: from the concept.
- **Look-alikes**: from the lemma-to-lemma edges, in the languages the learner knows.

Reviews change this graph only through rows under `data/curated/`, which the build re-applies (latest row wins):

| Review                            | What it changes                                         | Effect on the card                           |
| --------------------------------- | ------------------------------------------------------- | -------------------------------------------- |
| Meaning review: keep              | nothing; the word stays on the concept                  | stays a translation of that meaning          |
| Meaning review: form of           | the sense gets a form note (*são* is a form of *ser*)   | shown as a form, never listed as a translation |
| Meaning review: drop, sense drop  | removes one sense edge                                  | the word can no longer mean that concept     |
| Sense add                         | adds a sense edge the source lacked                     | a missing meaning appears                    |
| Pin                               | marks one sense as the lemma's best                     | chooses the card's gloss, level, translations |
| Lead                              | marks the first word of a language for a concept        | listed first among that language's translations |
| Look-alike review                 | adds or retracts a lemma-to-lemma edge                  | false-friend or cognate hint on the card     |

## Persistence vs representation

The models below are the **persisted** shape: thin, id-only records that are the
on-disk source of truth. Each edge is stored once, in one place, so nothing
drifts. Convenience navigation between objects (`sense.lemma`, `concept.lemmas`,
`lemma.senses`, ...) is a **representation-layer** concern: it is hydrated by the
store at load time (see "Store and queries") and excluded from serialization.
The persisted records never carry object back-references or derivable
membership, so `model_dump()` stays byte-stable.

## `Lemma` model

A `Lemma` is the lexical *token*: one surface form in one language. It always
carries a stable `id`, a normalised form, an optional part of speech, topic
tags, curated examples, and provenance. The id is derived from
`(text, language)` with case and accents **kept** (phase 8 step 9): pt `avó` and
`avô`, es `ordenar` and `ordeñar`, en `Be` (beryllium) and `be` are different
words, so they are different lemmas. Only Unicode composition and surrounding
whitespace are normalised. Search stays accent- and case-insensitive through
`normalized`, which is the lookup key, not the identity. The lemma stores **no meaning of its own** -
definitions, cross-lingual links, frequency, and CEFR complexity live on the
`Concept` and `Sense` it participates in.

```python
from lang_tools.lexicon.lemma import Lemma

lemma = Lemma(text="café", language="fr", part_of_speech="noun", topics=["food"])
lemma.id            # 16-char sha1 prefix of "fr::café"
lemma.normalized    # 'cafe'
lemma.has_accent    # True
lemma.length        # 4
```

## `Concept` model

A `Concept` is a language-independent unit of meaning (a synset). It stores its
`id`, per-language canonical `definitions`, and the concept-level enrichment
fields: `lexfile` (the coarse WordNet lexicographer class, e.g. `noun.motion`)
and per-language `examples` from phase 5.5 Step 4, plus `commonness` from phase
6. All are ILI-keyed, so they are the same in every language: OMW carries them on
the English/Princeton synset and they propagate to the concept (phase 5.54
Topics 1-2). Membership (which lemmas belong to it) is not stored here - it is
derivable from the `Sense` edges.

`commonness` is how common the *meaning* is, `log10(1 + semcor_total)` over the
concept's English SemCor counts. It is the signal that travels: SemCor is English
only, but phase 5.54 Topic 3 measured the concept-level value predicting the
*other* language's lemma frequency (es 0.34, it 0.49). `None` and `0.0` mean
different things and are kept apart - `None` is "no English member to count at
all", `0.0` is "an English member SemCor never tagged".

`definition_sources` records where each non-source gloss came from, per language:
`{"pt": "llm"}` for a gloss the phase-8 backfill generated. A language with no entry
carries the concept row's own source (OMW). It is what lets the gate count generated
content per language and a consumer show "machine-translated" next to a gloss.

`topics` are the concept's learner topics (`food`, `animals`, `places`, ...),
from phase 8. They belong to the meaning, not the word: `bank` is `money` in one
sense and `nature` in another. See [Topics](#topics-phase-8) below for where they
come from and how a lemma gets them.

Granularity note: example sentences live at the granularity their source
provides. OMW examples are concept-level, so they go on `Concept.examples`;
`Lemma.examples` stays for genuinely lemma-level sources. Today only OMW fills
either, so `Lemma.examples` is empty in the build.

```python
from lang_tools.lexicon.concept import Concept
from lang_tools.lexicon.concept_id import concept_id

cid = concept_id("library-building", "omw-en-03660909-n")  # c__{slug}__{hash[:12]}
concept = Concept(
    id=cid,
    definitions={"en": "a place full of books"},
    lexfile="noun.artifact",
    examples={"en": ["she returned the books to the library"]},
)
```

The id is supplied (not computed): it is built at ingestion from the stable
OMW/ILI source key via `concept_id`, and the model validates its
`c__{slug}__{hash}` shape.

Slugs are tiered for legibility (phase 05.55): the preferred-lemma slug when it
is unique across the build, else the slugified `lexfile` is appended as a
deterministic discriminant (`c__cut-noun-act__...` vs `c__cut-verb-contact__...`).
Concepts that still share a slug within one lexfile are true polysemy. Phase 8
adds tier 2: a qualifier of 1-3 words taken from the concept's own English gloss
(`hot-temperature` vs `hot-stolen-smuggled`), read from the committed
`data/curated/slug_qualifiers.jsonl` (see
[Maintenance jobs](#maintenance-jobs-phase-8)). On the five-language build it
takes the distinct slugs from 103,965 to 117,588 of 117,659 concepts; the few
left keep their tier-1 slug, and the hash keeps every id unique regardless.
Slug changes rebuild ids everywhere (senses, relations, sample) - they are never
patched into the Parquet post hoc, which is why every curated input keys on
`concept_key` (the slug-independent hash) rather than the full id.

## `Sense` model

A `Sense` is the explicit `lemma_id <-> concept_id` edge and the canonical
membership record. It also hosts the per-sense signals that must not live on the
token - `token_frequency`, `sense_frequency`, and `cefr_level` (with their
`*_is_estimated` flags) - `is_best`, set when a review pinned this sense as
the lemma's best one, `is_lead`, set when a review picked this lemma as the
concept's first word in its language, and `form_note`, set when an inflected form is linked to
its base word's concept (pt *são* on "be", "they are"; see the curated inputs
below). The "bank" polysemy trap is
the rationale: one lemma's two meanings differ in frequency and difficulty, so
those values belong on the sense. The id is computed from the endpoint pair.

```python
from lang_tools.lexicon.sense import Sense

sense = Sense(lemma_id=lemma.id, concept_id=concept.id, cefr_level="B1")
sense.id            # 16-char sha1 prefix over (lemma_id, concept_id)
```

The per-sense values are filled by the build's enrichment stage; see
[Frequency and complexity](#frequency-and-complexity-phase-6) below.

## Relation edge tables

Relations are stored as standalone edges, never embedded on the entities they
connect:

- `LookalikeRelation` is a symmetric lemma-to-lemma edge between two forms that
  look alike across languages, with a `kind`: a `full` false friend (no meaning
  in common), a `partial` one (only a minor sense shared) or a `cognate` (the main
  sense shared). Endpoints are held in canonical order
  (`lemma_id_a < lemma_id_b`) so each pair is stored once and dedups naturally.
  One `lookalikes` table holds all three kinds, because a learner's view of a
  word (a trap, free, or neither) needs them together.
- `ConceptRelation` is a typed concept-to-concept edge. Directional types keep
  their source/target order; symmetric types reuse the canonical-ordering trick.
- `SenseRelation` is a typed sense-to-sense edge, keyed on `Sense.id`. It holds
  antonymy, which WordNet states between word *senses*: collapsing it to lemmas
  would claim `light` is the opposite of `heavy` in its illumination sense.

All three reject self-edges with a `SelfRelationError`.

### The relation graph (phase 7)

The build stores these types, each the one direction of a WordNet inverse pair
or a type with no inverse (`relations.DIRECTIONAL_CONCEPT_RELATIONS` documents
what each orientation means):

| type | kind | `a -> b` means | edges |
| ---- | ---- | -------------- | ----- |
| `hypernym` | directional | a is a kind of b (dog -> animal) | 89,089 |
| `instance_hypernym` | directional | a is an instance of b (Rome -> national capital) | 8,577 |
| `mero_member` / `mero_part` / `mero_substance` | directional | b is a member / part / substance of a (car -> accelerator) | 22,187 |
| `entails` | directional | doing a entails doing b (buy -> pay) | 408 |
| `causes` | directional | a causes b (kill -> die) | 220 |
| `similar`, `also`, `attribute` | symmetric | similar adjective, "see also", noun <-> the adjectives that value it | 13,653 |
| `antonym` | symmetric | opposed concepts, **derived** from English sense antonymy | 3,802 |

plus 4,268 sense-level `antonym` edges in `sense_relations` (3,992 English, 276 pt).

How the OMW reader gets there (`ingestion.sources.omw`):

- **Both names of every inverse pair are read** and normalized to one stored
  direction (`SYNSET_RELATIONS`): `x hyponym y` and `y hypernym x` become the
  same edge, as do `holo_*` / `mero_*` and `instance_hyponym` /
  `instance_hypernym`. Symmetric types are put in canonical order, so a link
  stated from one side only still dedupes.
- **Only a lexicon's own relations are read** (`wn.Wordnet(..., expand="")`).
  In OMW 1.4 only English carries relations; by default `wn` projects English's
  graph onto the other wordnets through the ILI, and reading that projection
  produced ~250k phantom dangling targets and looked like missing taxonomy. Since
  concepts are grouped by ILI, English's edges already connect every language.
  The pt wordnet, OpenWordnet-PT, states relations of its own but has hypernym and
  hyponym the wrong way round (its *canine* lists *dog* as a hypernym), which
  against English's links ties every edge and drops it; so its synset relations
  are not read (`NO_RELATION_LEXICONS`), and its sense antonyms, which have no
  direction, are.
- **Contradictions are resolved by support.** A directional edge stated in both
  orientations keeps the better-supported one; a tie drops both. OMW 1.4 has one
  such pair, the WordNet 3.0 `restrain` / `inhibit` cycle.
- **Antonymy is stored sense-level and derived to concept level.** Each English
  sense antonym also becomes a concept `antonym` edge with provenance `derived`,
  which is how the languages whose wordnets carry no sense relations get
  opposites at all: es `feliz` reaches `triste`. pt has its own sense antonyms
  (*aberto* / *fechado*) as well as the derived ones (`quente` reaches `frio`).
- A link whose target does not resolve is counted and dropped, never emitted
  half-formed. Deferred: `domain_*` / `exemplifies` (topic metadata, phase 8)
  and `derivation` / `pertainym` (English-only morphology).

Hypernym depth (phase 6's CEFR input) walks `hypernym` **and**
`instance_hypernym` (`relations.TAXONOMY_RELATIONS`). `wn`'s `hypernyms()`
returned instance links too, so before phase 7 they were stored as `hypernym`
and phase 6 fitted its cutoffs on depth that counted them; walking both keeps
every band exactly where phase 6 left it.

## Store and queries

`LexiconStore` (`lang_tools.lexicon.lemma_store`) is the read/query layer over
the whole graph. It builds a single **indexed SQLite database** from the corpus
and answers every query with `SELECT`s, reconstructing the thin models through
the codec. The module also exposes a process-wide default store (built lazily on
first use) and thin delegating helpers - the stable surface `lang-tutor` and the
webapp consume:

- Lemmas: `get_all_lemmas`, `get_lemma_by_id`, `get_lemmas_by_language`,
  `get_lemmas_by_topic`, `get_lemmas_filtered` (optional `query` prefix,
  folded like `normalized`, and `limit` / `offset` paging ordered by the folded
  form), `count_lemmas_filtered`. A lemma's `topics` as returned
  here are **derived**: its own curated tags plus the topics of every concept it
  has a sense in, computed once per cache build into an indexed `lemma_topics`
  table, so a topic filter is a lookup rather than a scan.
- Concepts: `get_all_concepts`, `get_concept_by_id`.
- Adjacency: `concepts_for_lemma`, `lemmas_for_concept` (optional `language`;
  it leaves out the inflected forms, a sense with a form note, as a hydrated
  concept's `lemmas` does), `senses_for_lemma`, `senses_for_concept` (every edge).
- Edges: `get_false_friends_for_lemma` (returns `(other_lemma, edge)` pairs,
  resolving symmetry), `concept_relations_for` and `sense_relations_for` (both
  with an optional `relation_type`; a symmetric edge is found from either end).

These are point lookups and bounded adjacency joins, not aggregations.

### Drill cards (phase 9)

A drill needs more than the thin `Lemma`: what the word means, how hard it is,
and how to say it in another language. `LemmaCard` (`lang_tools.lexicon.card`)
is that learner-facing read model, computed by the store at query time and
never persisted:

- `lemma`: the thin token, unchanged.
- `concept_id`, `cefr_level`, `sense_frequency`: the lemma's **best sense**.
  That is the sense a review pinned (`Sense.is_best`), else the highest
  `sense_frequency`, ties going to the more common concept
  (`Concept.commonness`), then the easier band.
- `form_note`: the best sense's form note, when the lemma is an inflected form
  linked to its base word's concept (pt *são*: `3rd person plural present of
  "ser": they are`); `None` otherwise.
- `gloss`: the best concept's definition in the requested gloss language.
- `translations`: language -> the concept's other lemmas, most frequent first,
  except that a word comes before a symbol (a digit, one letter, or a Roman
  numeral on a number concept), and a single word before a phrase when the word
  is the more common of the two. wordfreq ranks *x*, *2* and *i* above *ten*,
  *two* and *one*, so without it pt *dez* would show "x" and *quatro* "Little
  Joe"; the frequency test keeps "in love" ahead of *potty* and "Black person"
  ahead of *blackamoor*. A reviewed lead (`Sense.is_lead`) goes first of all, so
  pt *carreira* shows "career" ahead of *calling*, which keeps the verb form's
  count. The lemma's own language lists its synonyms. An
  inflected form (a sense with a form note: pt *anos* on "year") is never listed,
  since it is a form of a member, not another word for the concept.
- `examples`: the concept's example sentences in the lemma's language.
- `topics`: the best concept's topic tags (`Concept.topics`), sorted; empty when
  the concept has none.

The commonness tie-break matters outside English. The SemCor prior that splits a
lemma's frequency across its senses is English-only, so every sense of a pt lemma
ties on frequency. Without the tie-break, pt *casa* picks "apartment" over
"house", and *falar* picks "deal" over "say".

`lemma_cards(CardQuery)` returns a bounded list (at most 500, default 50). A
one-letter lemma is never in it: as a card it teaches a letter name or a unit
symbol (pt *d*, *c* "one hundred"); `lemma_card` still reads it by id. The
filters are:

- language;
- CEFR window (`min_cefr` / `max_cefr`);
- topic, part of speech, exact or minimum length;
- `min_zipf`, a floor on the card's `sense_frequency` (the best sense's share of
  the lemma's frequency, Zipf scale, inclusive), so a common word whose card shows a
  rare meaning is left out too. Once set, a card with no frequency is left out;
  unset keeps every card. It is applied in the same SELECT as the other filters, so
  the limit counts only the cards that pass;
- `exclude_part_of_speech`, the classes left out, by default the function words
  (`FUNCTION_WORD_POS`: pronoun, determiner, preposition, conjunction), whose cards
  exist for a client that chooses to drill them. An empty list keeps every class; over
  HTTP an empty value does it (`?exclude_part_of_speech=`), and a query for one
  function-word class sends both keys (`?part_of_speech=pronoun&exclude_part_of_speech=`);
- `include_forms`, off by default: the inflected forms (a card with a form note,
  pt *anos*, *foi*, from the inflection rules or a reviewed row) are left out, since
  a form's card is its base word's card and a drill of the base teaches it;
- `accented_only` and `single_word`, which means one lowercase alphabetic token,
  so no proper nouns, compounds or digits;
- `require_translation` (in every `translation_languages`), `require_example`,
  `example_mentions_lemma` (an example that contains the lemma's text, since a
  concept's examples are shared by all of its lemmas);
- `exclude_ids`.

The order is random (seeded with `seed` for a reproducible sample) or
`frequency`. `lemma_card(lemma_id)` returns one card, and
`lemma_sense_cards(lemma_id)` returns one card per sense, best first, for a
page that shows every meaning.

Both read a narrow `lemma_drill` table, derived once per cache build like
`lemma_topics`. It holds each lemma's best sense and its text flags, indexed on
`(language, cefr_level)`. A query filters and orders that table alone and fetches
only the picked lemma rows, so a 200-card window over the full corpus takes
20-50 ms.

**Look-alikes on cards (phase 11).** A `CardQuery` with `known_languages` (a
learner who knows en and it is learning pt) fills `LemmaCard.lookalikes`: the
lemma's look-alike edges toward those languages, as `LookalikeHint` rows
(language, word, kind, English note), with false friends first.
`LemmaCard.is_trap` and `has_cognate` read them. A false friend's hint also
carries `means`: the words of the look-alike's own best sense in the other known
languages, the same pick its own card makes. A drill that asks in en can then
show what an it false friend mainly means (pt *bravo* "angry", it *bravo*
"good"). A cognate's main meaning is the card's own, so its `means` stays empty. A false
friend's `shares_meaning` is true when a review found the card's word is also used for
that main meaning (see the shared meanings below).
The `lookalike` filter keeps
`trap` lemmas, `cognate` lemmas (a cognate and no trap), or `none` (neither), all
relative to the known languages. Adding a language to the learner's list is just
one more list item, since the edges are pairwise and the view is computed at read
time.

Known limit: the best sense of a frequent form can still be a rare reading. The
closed-class drops and the one-letter rule remove the function words and letters, and
the card-sense review (below) has checked the 1,000 most frequent pt cards; es, fr
and it are not reviewed, so their top cards still hold such picks (fr *comment*
"yak", es *china* "pebble").

### Hydration and the guard

The serialization-excluded back-references (`sense.lemma` / `sense.concept`,
`lemma.senses` / `lemma.concepts`, `concept.senses` / `concept.lemmas`) are
filled **on demand**, per call, by the store's `hydrate_lemma`,
`hydrate_concept`, and `hydrate_sense` methods - a bounded 1-2 hop SQLite read,
not an eager whole-graph pass. Hydrated instances are built fresh on each call,
so there is no shared-instance identity. Read the back-references through the
`resolve_*` accessors (`sense.resolve_lemma()`, `lemma.resolve_senses()`,
`concept.resolve_lemmas()`, ...): an object that was not hydrated raises
`NotHydratedError` (`SenseNotHydratedError` for a sense endpoint) rather than
returning `None` silently. The persisted `lemma_id` / `concept_id` stay the
always-available fallback.

The circular back-references (`Lemma` <-> `Sense` <-> `Concept`) are resolved by
calling `model_rebuild()` on all three classes in the store module, where every
referenced class is in the runtime namespace.

### Storage format and the runtime engine

The source-of-truth corpus is **Parquet (zstd)** under `data/lexicon/`, one file
per table, with the large tables (`lemmas` / `senses`) partitioned per language,
all under git-LFS. The on-disk format is hidden behind a codec seam
(`lang_tools.lexicon.codec`). `pyarrow` is a base dependency (reading the corpus
is the store's only load path); `duckdb`, the `store` extra, backs the inspect/QA
path alone.

The runtime engine is **SQLite only** - one indexed database, built from the
corpus on load. There is no resident/SQLite dual mode: the full corpus as
in-memory pydantic dicts is ~1.9 GB resident, so a single SQLite code path serves
both the tiny sample and the full corpus at ~0 resident. `from_data_fol` has a
**single load path**: it reads the Parquet under `data/lexicon/` and raises
`CorpusNotFoundError` when the folder holds no corpus.

The load is lean and cached (phase 5.3). By default `from_data_fol` **streams**
each table's lean Parquet rows straight into SQLite, one table at a time, without
building pydantic models - the profiling showed that retaining ~580k models is
what drove the load's memory peak (and made a small box swap-thrash / OOM). The
built database is **persisted** beside the corpus (`<corpus>/_store.sqlite`,
gitignored) and reused while a content signature over the Parquet files is
unchanged, so a warm load is a bare `sqlite3.connect` (~1 ms). A changed corpus
rebuilds automatically. Pass `validate=True` for the slower row-validating path
(every row parsed through its model, raising `MalformedRecordError` on a bad row),
or `db_path=":memory:"` / `use_cache=False` to skip the persisted cache. For
bulk/overview reads of the full corpus prefer `inspect_table` (DuckDB) over
`get_all_*`, which reconstructs every model.

The full corpus is produced by the ingestion phase under `data/lexicon/`. For
local development the committed JSONL **sample seed** under `data/bootstrap/` (a
small, diffable, text-only fixture) is parquetized into its **own** corpus at
`data/bootstrap/lexicon/` by the `parquetize_seed.ipynb` notebook - kept separate
from the real `data/lexicon/` build so the two never overwrite each other. The
seed is an input, never a runtime source - the store always reads Parquet.
Since phase 05.59 the seed is **carved by the build**, not hand-written:
`02_transform.ipynb` passes `sample_data_fol=data/bootstrap` so `carve_sample`
writes the slice corpus directly, then exports those tables back to the committed
JSONL so source and Parquet agree. Regenerate it by re-running that notebook and
`git add -f` the JSONL (it lives under the gitignored `data/`).

### Inspect and edit

Nothing human-readable is committed, so `lang_tools.lexicon.corpus` exposes
explicit operations over the Parquet (driven from `notebooks/lexicon_corpus/`, a
thin caller):

- `inspect_table(name, *, data_fol, lang=, where=, limit=)` runs read-only
  DuckDB SQL over the Parquet - no import step.
- `export_table` / `import_table` are the validated edit round-trip: export to a
  transient JSONL, hand/LLM-edit it, then re-import. The import validates **every
  row through the pydantic model** (a renamed/missing column or bad value raises
  `MalformedRecordError`) before rewriting the canonical Parquet. The JSONL is
  scratch, never committed; schema changes regenerate from ingestion, not
  line-patched.

### Data-quality checks (phase 05.56)

`lang_tools.lexicon.quality` holds the read-only QA pass over a built corpus,
extracted from the 05.4 diagnosis notebook so the SQL and the report prose have
one source of truth. `run_quality_checks(data_fol)` executes a registry of named
DuckDB checks (row counts, edge reconciliation, gloss/example/lexfile coverage,
slug collisions, `definition == lemma`, provenance snapshot, ...) and returns a
typed `QualityReport`; `render_report` / `write_report` turn it into a markdown
report that leads with twelve regression invariants. Four are 05.56's:

- kaikki-tagged rows are 0 (the 5.5 cleanup holds on disk);
- dangling sense / relation endpoints are 0;
- lemmas without a sense are 0;
- `definition == lemma` rows stay at or below the recorded baseline
  (`DEFINITION_EQUALS_LEMMA_BASELINE`). Re-scoped in phase 05.55: only a gloss
  equal to the concept's *sole* member form in that language counts (genuinely
  thin); a gloss that coincides with a *different* member of a multi-member
  synset is a valid short definition and is excluded. The 05.55 gloss repair
  drove the count to 0 and the baseline is now **0**, so any newly introduced
  thin gloss fails the gate.

Four more arrived with phase 6, guarding the frequency / CEFR signals:

- the lowest per-language token-frequency coverage stays at or above
  `TOKEN_FREQUENCY_COVERAGE_FLOOR` (measured 78.5-85.2%, floor 70; the gap is
  real data, not a defect to drive to zero, so the floor sits below the worst
  language with slack and catches a broken join rather than a missing word);
- no sense carries a `sense_frequency` without a `token_frequency` to split;
- every non-English or multiword sense is flagged `frequency_is_estimated`;
- every `cefr_level` is a valid band and is flagged `cefr_is_estimated`, since
  no graded list is ever merged.

Two more arrived with phase 7, guarding the relation graph, and the dangling
invariant now covers `sense_relations` endpoints too:

- every stored relation type is in the reviewed vocabulary
  (`CONCEPT_RELATION_TYPES` / `SENSE_RELATION_TYPES`), so a new OMW type cannot
  reach the corpus unreviewed;
- no directional type holds both `(a, b)` and `(b, a)`, and symmetric types are
  always `a < b` - the property the inverse-pair normalization exists to give.

The report also lists edges per table and type, and the provenance snapshot
splits `concept_relations` into `omw` and `derived`, so a lost type shows up in
the report diff.

Phase 8 added the eleventh: every concept topic is in the reviewed vocabulary of
`data/curated/topics.json` (a topic with no reviewed table at all counts as
unreviewed), with topic coverage per language and concepts per topic reported
beside it. Phase 11 added the twelfth: every look-alike edge is well formed (see
[Look-alikes](#look-alikes-false-friends-and-cognates-phase-11)).

The notebook under `scratch_space/09_concept_model/05.4_data_quality/` is a thin
caller that regenerates `report.md` wholesale on every run - the report is
generated, never authored. Re-run it after every re-ingestion or maintenance
pass; it is the lightweight regression harness. Needs the `store` extra
(DuckDB); a missing corpus raises `CorpusNotFoundError`.

### Maintenance loop (phase 05.55)

`lang_tools.lexicon.maintenance` is the propose -> review -> apply loop over
the corpus - the first concrete run of the phase-8 maintenance machinery,
driven by the thin notebook `notebooks/lexicon_maintain/gloss_repair.ipynb`:

- **Propose**: `thin_gloss_worklist(data_fol)` finds the `definition == lemma`
  residue using the *same* sole-member CTE as the quality gate (shared query,
  so worklist and invariant cannot drift), enriched with the repair context
  (member forms, English gloss and members, lexfile, hypernym gloss). The
  [`build_gloss_repair_chain`](llm.md) chain drafts one `GlossProposal` per
  entry, grounded strictly in that context; `write_proposals` lands them in a
  reviewable JSONL under the gitignored staging area.
- **Review**: a human edits the JSONL - refines `proposed_definition` and flips
  `status` to `accepted` / `rejected`. Nothing applies unreviewed.
- **Apply**: `apply_gloss_proposals` rewrites only the accepted glosses.
  Because the generic `export_table` / `import_table` round-trip does not carry
  the on-disk `source` column, apply edits the concepts table at the raw-row
  level: every untouched row keeps its provenance tag and each edited row
  re-tags `llm`. Concept ids never change (glosses do not feed `concept_id`),
  so senses and relations stay valid. An accepted proposal whose concept id is
  missing raises `ProposalConceptNotFoundError`.
- **Gate**: re-run `run_quality_checks`; the `definition == lemma` invariant
  converges to 0.

**Curated overrides - what makes a repair survive a rebuild (phase 05.58).**
`apply_gloss_proposals` edits `concepts.parquet`, and a full rebuild regenerates that file
from OMW, so on its own an applied gloss repair is silently reverted by the next
`build_initial` run. Accepted proposals therefore also live in `data/curated/gloss_overrides.jsonl`, committed
to git (force-added, since `data/` is gitignored wholesale - the same treatment the
`data/bootstrap/*.jsonl` seed gets). `build_initial` calls `load_gloss_overrides` /
`apply_gloss_overrides` right after `transform`, setting each override's gloss and
re-tagging that row `llm` before anything is written, so a rebuild reproduces the curated
state instead of erasing it. The applied and stale counts land in `BuildSummary` and in
`_build.json`.
An override naming a concept id the build no longer contains is **stale** - ids are
rebuilt, so a re-slug can outdate one. Stale overrides are logged and counted, never
fatal: failing the build would block every rebuild after a legitimate re-slug, and the
gate already catches the consequence.
So the reviewer's loop ends in two places: apply to the corpus you have, and append to the
curated file so the next build keeps it.

### Maintenance jobs (phase 8)

Phase 8 generalizes that loop: every LLM job proposes rows into a committed curated
file under `data/curated/`, a person (or a mechanical check the phase allows)
reviews them, and the **build applies the accepted rows**, so a rebuild reproduces
them. Rows key on `concept_key`, which survives the re-slugs the jobs themselves
cause. `maintenance` holds the shared pieces (`ReviewStatus`, `write_jsonl` /
`read_jsonl`, `curated_path`, `load_curated`, which returns accepted rows only).

| Curated file | Written by | Review | Applied by |
| --- | --- | --- | --- |
| `gloss_overrides.jsonl` | gloss repair (05.55) | human | `apply_gloss_overrides` |
| `topics.json` | hand-written table | human | `assign_topics` |
| `slug_qualifiers.jsonl` | `slug_qualifier` chain | `check_qualifiers` (mechanical) | `sources.omw._tiered_slugs` |
| `member_form_drops.jsonl` | `form_review` chain; card-sense review; unranked-word review; meaning review | human; the reviewing agent, under a rulebook | `apply_form_drops` |
| `gloss_backfill.jsonl` | `gloss_translate` chain | sampled human review | `apply_gloss_backfill` |
| `best_senses.jsonl` | card-sense review; false-friend meaning review | the reviewing agent, under a rulebook | `apply_best_senses` |
| `lead_translations.jsonl` | meaning review (lead batches) | the reviewing agent, under a rulebook | `apply_lead_translations` |
| `shared_meaning_log.jsonl` | shared-meaning review | the reviewing agent, under a rulebook | `apply_shared_meanings` |
| `sense_additions.jsonl` | card-sense review; meaning review (forms); cognate-gap review | the reviewing agent, under a rulebook | `apply_sense_additions` |
| `commonness_buckets.jsonl` | unranked-word review | the reviewing agent, under a rulebook | `unranked_review.with_bucket_zipf` |
| `unranked_review_log.jsonl` | unranked-word review | the reviewing agent, under a rulebook | log only |
| `meaning_review_log.jsonl` | meaning review | the reviewing agent, under a rulebook | log only |
| `false_friend_meaning_log.jsonl` | false-friend meaning review | the reviewing agent, under a rulebook | log only |
| `cognate_gap_log.jsonl` | cognate-gap review | the reviewing agent, under a rulebook | log only (its `a` rows are also sense additions) |
| `concept_additions.jsonl` | written by hand for a meaning WordNet lacks, or from a card-sense reviewer's proposal the user accepted | human | `apply_concept_additions` |

Each job has a thin notebook under `notebooks/lexicon_maintain/` (`gloss_repair`,
`slug_qualifiers`, `form_review`, `gloss_backfill`). The jobs run through
`llm.runner` (checkpointed live or Batch runs with measured usage, see
[LLM chains](llm.md#running-a-chain-over-a-corpus-worklist)), and the notebooks
encode the spending rule: run a small live sample, read its measured cost, compare
models if the choice is open, and only then flip `RUN_PAID` for the full batch.

The member-form drops apply right after `transform`, and once more after the
inflection stage to the senses the rules made, so a reviewed drop also retires a
generated form that is no form at all (pt *paris* is not "you give birth"). The second
pass touches only rule-made senses, so a reviewed sense addition still wins over a
drop of the same link.

The 2026-10 runs: 23,012 slug qualifiers accepted of 23,476; 161 member-form drops
proposed and reviewed (153 dropped, 8 kept: real names the model read as
definitions, and two pairs joined by "et" / "ou" that want splitting); 174,315
glosses backfilled across fr, pt, es and it.

One drop is a rule, not a reviewed file. WordNet has no concept for a preposition,
article, conjunction, pronoun or contraction, yet the pt, es, fr and it wordnets attach
some of them to content concepts as fragments of a longer phrase (pt *com* is "with
success", *para* "toward the east"). `ingestion.closed_class` holds a closed-class word
list per language, and the build drops every sense of a lemma on it (and the lemma, left
without a sense) right after the member-form drops, through the same
`apply_form_drops`. Words that are also common content words are left off the lists (es
*bajo*, fr *son*, *ton*, *or*, *vers*, it *verso*, *sopra*, *sotto*, pt *caso*, *devido*,
*consigo* "I manage", and *um* / *uma*, also the number "one"), and English is exempt.
A closed-class word still gets a card, through a curated concept (below): the pt words of
the top 1,000 link to 64 of them, from *eu* "I" and *de* "of, from" to *do* "of the"
with a form note, and their lemmas carry a function-word part of speech (`pronoun`,
`determiner`, `preposition`, `conjunction`), so a client can leave them out of drills.
The 2026-11 build dropped 230 senses and 117 lemmas this way (the curated links then bring
the lemmas back); the manifest records it under `closed_class`.

The best-sense pins (`ingestion.best_senses`) fix the other way a card shows the wrong
meaning. Outside English every sense of a lemma ties on frequency, so concept commonness
picks, and a common concept the lemma reaches only through a rare reading wins (pt
*tarde* "night", *um* "a bit"). A `BestSense` row names the lemma and the
`concept_key` of the right sense; only the latest row of a lemma counts, and a row with
no concept retracts an earlier pin. The build sets `Sense.is_best` after every drop,
and the manifest records the pins applied and the stale rows under `best_senses`.
A pinned lemma then takes the part of speech of its pinned concept's lexfile class, so the
class a card filter reads is the card's (pt *um* is a determiner for its card "a, an", not
a noun; *hoje* an adverb); the manifest counts the lemmas changed as
`part_of_speech_changed`.
The card-sense review pins pt cards; the false-friend meaning review
(`ingestion.false_friend_meaning_review`, rulebook
[Reviewing false-friend meanings](../guides/false_friend_meaning_review.md)) pins the en and
it words that are a full or partial false friend of a pt word, so a hint's `means` names what
the look-alike mainly means (it *dito* "finger", not "toe").

The lead translations (`ingestion.lead_translations`) fix the word a card pairs. A card
lists a concept's words by frequency, and wordfreq counts a surface form, so an en noun
that is also a frequent verb form keeps the verb's count: *calling* leads *career* on pt
*carreira*, *being* leads *existence* on *existência*. Most -ing leads are right
(*building*, *meeting*), so a review names the lead instead of a rule. A
`LeadTranslation` row names the `concept_key`, the language and the leading lemma; only
the latest row of a concept and language counts, and a row with no lemma retracts. The
build sets `Sense.is_lead` after the best-sense pins, and the manifest records the leads
applied and the stale rows under `lead_translations`.

The shared meanings (`ingestion.shared_meanings`) say which false friends' main meaning
the pt word has too: it *tardi* mainly means "late", and pt *tarde*, mostly "afternoon",
also means "late", so `means` offers no trap there. A `SharedMeaningRow` names the pt
word, the look-alike and a label (`s` the pt word is used for that meaning, `d` it is
not, `w` the main meaning shown is wrong, which sets nothing and lists the pair); only the
latest row of a pair counts, so a later `d` retracts an `s`. The review that writes the rows
is `ingestion.shared_meaning_review` (rulebook
[Reviewing shared meanings](../guides/shared_meaning_review.md)): a worklist of every full and
partial pair, the gold pairs first, served in batches that show the pt word's senses and the
look-alike's main meaning, and applied into the log. The build sets
`LookalikeRelation.shares_main_meaning` on the edge of each `s` row right after the
look-alikes, and a card's
`LookalikeHint.shares_meaning` carries it for a false friend. A row whose pair has no
false-friend edge is stale and skipped; the manifest records both counts under
`shared_meanings`.

The sense additions (`ingestion.sense_additions`) fix the third way: the word's everyday
meaning is not linked at all (pt *sim* has only "yea", *aí* only "yonder"), or every link
was wrong and the review removed the word (pt *vinte*). A `SenseAddition` row names the
lemma, its text, and the `concept_key` to link; only the latest row of a (lemma, concept)
pair counts, and an `add: false` row retracts it. The stage runs right after the drops, so
an addition wins over a drop of the same link, and before enrichment, so the new sense gets
its frequency and band like any other. A lemma the build lacks is created, with the
concept's part of speech, so a removed word comes back with its look-alikes. Added lemmas
and senses carry the `manual` provenance tag. A row may carry a `form_note` for an
inflected form, which the card shows. The manifest records the senses added, the lemmas
created and the stale rows (a concept the build lacks, or a word that does not give the
row's `lemma_id`) under `sense_additions`. A closed-class word takes an addition only to a
curated concept: the hand corrections refuse a link to a WordNet one.

The cognate-gap review (`ingestion.cognate_gap_review`, rulebook
[Reviewing it cognate gaps](../guides/cognate_gap_review.md)) adds the it cognates a pt card's
meaning lacks: its worklist is every `cognate` look-alike in it of a drill card, of the card's
part of speech, with no sense on the card's concept, in level order. An `a` label appends an
accepted sense addition of the cognate on the card's concept, a `n` only a row of
`cognate_gap_log.jsonl`, and a later `n` on a pair that had `a` appends the `add: false` row
that retracts it.

The inflected forms (`ingestion.inflections`) get a lemma by rule rather than by row. The
sources list base words only, so a frequent pt form such as *anos*, *foi* or *boa* had no
lemma unless a reviewed sense addition created it. The module generates the forms of each pt
base word from rules of our own, with no third-party morphology table: a noun's plural, an
adjective's feminine and plurals (and the feminine of a noun naming a person, lexfile
`noun.person`: *bióloga*), a verb's finite forms, personal infinitive, gerund and past
participles. The verbs follow the regular -ar, -er and -ir paradigms with their spelling
changes (*fiquei*, *conheço*), the stem changes of some -ir verbs (*sinto*, *durmo*) and a
written table of 28 irregular verbs and their compounds (*ser*, *ter*, *manter*, *pôr*,
*propor*). Imperatives, diminutives, superlatives and clitic forms are not generated. A
form several bases give gets one: an adjective that is the feminine of another adjective
base gives way to it (*novas* of *novo*), a verb gives way to its own participle used as a
word (*estados* of *estado*, *comidas* of *comida*), a second-person or pluperfect reading
gives way to any other (*partes* of *parte*, not "you leave"), and then the more frequent
base wins (*foi* of *ser*, not *ir*). The stage runs right after the sense additions, so
every reviewed form is a lemma already and wins, and before enrichment. It keeps the forms
of `wordfreq` zipf 3.0 and up (`INFLECTION_ZIPF_FLOOR`) that are not closed-class words; a
form the build lacks gets a lemma with the `inflection` provenance tag and a copy of its
base's senses of the form's class, each with a form note written from the tags
(``3rd person singular preterite of "ser"``, ``plural of "ano"``; no English rendering).
A form the build already has gets the base's senses only for a noun or adjective reading
whose class it has no sense of: OpenWordnet-PT lists *nova* only as the star, so *nova*
gains "feminine of *novo*", while *irmã* and *leis*, nouns already, are left alone. A verb
reading of an existing word is never added (a common word that spells a verb form, *casa*
or *fala*, would gain a sense it rarely has), and a word with a reviewed row is left alone.
After the best-sense pins, a form whose base is pinned takes the same pin, so its card is
its base's card. Measured against the Wiktionary analyses (kaikki, read only to measure,
never by the build), about 98% of the forms have the same base or an equivalent one. The
2026-11-13 build added 12,949 pt forms and extended 239 existing words, with 73,916 senses in
all, and 1,075 pins from their base; the manifest records them under `inflections`.

Some meanings have no WordNet concept to link to: WordNet has no modal verbs, so pt *pode*
"can" and *deve* "must" have nothing to be added to (en *can* is a tin can, *must* grape
juice), and no pronouns, articles, prepositions or conjunctions. The concept additions (`ingestion.concept_additions`) create such a concept. A
`ConceptAddition` row names a stable `source_key` (`manual:can-be-able`), the slug, the
nearest lexfile (a WordNet class, or a function-word class: `pron.personal`,
`det.article`, `prep`, `conj`, which gives a created lemma its part of speech), the English
gloss and the English members; the id is built from the key
like a synset's, so its `concept_key` is stable. Only the latest row of a key counts, and
an `add: false` row retracts it. The stage runs right before the sense additions, so an
addition can link a word of any language to the new concept; it creates the English member
lemmas the build lacks, and the concept, its members and senses carry the `manual` tag. A
row whose key is already taken, or whose slug is not a valid id slug, is stale. The
manifest records them under `concept_additions`.

The pins and the wrong links of the most frequent cards come from the card-sense review
(`ingestion.sense_review`, command line `sense_review_cli`), run by agents through the
same batch harness as the look-alike review (`ingestion.review_batches`: the work-folder
lock, the row append, the rulebook hash). The worklist is the top 1,000 single-word cards
of a language in the cards' frequency order. Each served item shows a word with every
sense in the card's pick order, and the reviewer keeps the card, pins another sense, drops
the links the word never means (pt *seja* "are", the unit: a form of *ser*), drops
them all, which removes the lemma, or adds the missing meaning by its concept key (found
with `sense_review_cli concepts`). Every reviewed lemma gets a `BestSense` row (no concept
when the card stays), every dropped sense a `FormDrop` row of kind `wrong link`, and every
added link a `SenseAddition` row whose sense the `BestSense` row pins, so all reach the
build as curated inputs. Hidden gold lemmas score the card each label leads to. The rules
are in [Reviewing card senses](../guides/sense_review.md).

A lemma already reviewed is served again by `recheck`, which picks listed lemmas whose
latest `BestSense` row predates the current rulebook, or any listed lemma with `--force`, for
new evidence that a card is wrong; `worklist-removed` first appends the lemmas a review removed,
which are served with the links it dropped, and `worklist-add` appends listed lemmas the
worklist never held. A second review of the
same lemmas (`recheck --shadow`, applied with `--shadow`) writes no curated row, only each
item's outcome to `sense_review_shadow_log.jsonl`, and `agreement` compares it with the
first review: how often two reviewers reach the same card, drops and addition under the
same rules. The method is in [Missing senses](../guides/missing_senses.md).

A wrong verdict is corrected by hand with a later row, since only the latest row counts in
each file: `sense_review_cli restore` writes a `drop: false` row that brings a dropped sense
back, with its lemma, `pin` pins another sense, `add` links and pins a missing meaning
(`add --retract` takes back an addition, since an addition wins over a drop; `add --no-pin`
links without the pin, for a translation of a word whose everyday meaning is another concept),
and `drop` drops a wrong link met outside a batch.

## Ingestion

`lang_tools.lexicon.ingestion` exposes two per-file loaders, both yielding thin
`Lemma` instances tagged with the originating source (the Wiktionary/kaikki
JSONL loader was removed with the kaikki enrichment leg in phase 5.5):

- `load_csv(path)` reads a flat CSV with required columns `text` and
  `language` plus optional `part_of_speech`, `topics` / `secondary_topics`, and
  `example_sentence` / `example_translation`. Other columns (e.g. legacy
  frequency or translation columns) are ignored. Raises
  [`CSVColumnsMissingError`](../reference/lang_tools/lexicon/ingestion/csv_loader/)
  on missing required columns.
- `load_static_list(entries)` ingests an in-memory list of dicts (the
  `worldly-words` flow).

`merge_lemmas(left, right)` and `deduplicate(lemmas)` collapse records that
share an id, merging their topics, examples, and sources.

### Initial build pipeline (phase 5)

On top of the per-file loaders, `ingestion` ships the one-time **initial build**
that populates the whole corpus from external sources. It is linear by design -
the Parquet tables are the source of truth, so there is no base/overlay split
(the step-by-step procedure is in
[Rebuilding the corpus](../guides/rebuild_corpus.md)):

```
sources (OMW via wn, CILI gloss map, wordfreq)
  -> acquire   (download -> data/_raw/lexicon/ cache + _build.json manifest)
  -> transform (raw -> source-tagged concepts/lemmas/senses)
  -> enrich    (frequency + CEFR onto the senses, commonness onto the concepts)
  -> write     (codec _dump_table -> data/lexicon/*.parquet, the source of truth)
  -> sample    (carve a small slice for lang-tutor + tests)
```

- **`acquire`** pulls the raw sources into the gitignored, regenerable cache and
  pins their exact versions in a `_build.json` manifest. `download_omw` wraps
  `wn` (the `ingest` extra); the manifest is
  the only seam a future re-ingestion merge diffs against (the machine baseline
  is *reconstructible* from the pinned cache, so no base snapshot is committed).
- **`sources.omw`** is the concept backbone: `wn_synset_entries` flattens OMW
  synsets (the only place that touches `wn`), and the pure `group_to_records`
  groups them by shared ILI key into one `Concept` per meaning (this is the
  cross-lingual cognate grouping) plus the member `Lemma`s and `Sense` edges.
  pt comes from upstream OpenWordnet-PT (`own-pt`, CC BY 4.0, pinned at its own
  release in `PINNED_VERSIONS`) rather than OMW's CC BY-SA copy; its definitions and
  examples, partly Wikipedia text, are not read (`NO_TEXT_LEXICONS`), so pt glosses
  come from the curated gloss backfill.
  Both the download (`download_omw`) and the read select by a **single explicit
  lexicon** via the `OMW_LEXICONS` map / `_omw_lexicon` helper, never the `omw`
  collection or a bare `lang=` filter: the collection pulls every member wordnet
  and a bare `lang` can match two installed wordnets (`it` matches both `omw-it`
  and `omw-iwn`) and silently merge them, breaking determinism. An unmapped
  language raises `UnknownOmwLanguageError`.
  Member forms are passed through `unescape_form` and then tested by
  `is_malformed_form`; the ones that match are dropped at ingestion with their
  would-be senses, never minted as lemmas. The rule covers URL-encoded Wikipedia
  anchors from the WOLF-derived `omw-fr` wordnet (phase 05.55) and, from phase
  05.57, leftover HTML markup plus MultiWordNet's `GAP!` / `PSEUDOGAP!`
  placeholders - the markers it writes for a synset with no lexicalization in
  that language, which had reached the corpus as ordinary Italian noun lemmas.
  `unescape_form` runs first and to a bounded fixed point (some forms are
  doubly escaped), so a form that unescapes to a real word - `frénésie` - is
  repaired rather than dropped, and only genuine markup is left for the filter.
  Placeholders match exactly and case-insensitively so that the real lemmas
  en `gap` and pt `Gap` survive.
- **`sources.cili`** loads the permissive CILI English-gloss map, used only as
  an ILI-keyed fallback when OMW left a concept's English gloss blank (dormant
  on English-inclusive builds; kept for English-excluded ones). The kaikki
  enrichment leg was removed in phase 5.5 Step 1 (CC-BY-SA isolation); `kaikki`
  survives only as a legacy provenance value that no writer emits.
- **`transform`** returns `TaggedTables` - the five tables plus a parallel
  per-row provenance tag (`omw` / `cili` / `llm` / `manual`). OMW rows are
  tagged `omw`; a concept whose English gloss came from the CILI fallback is
  tagged `cili`.
- **`sources.frequency`** answers "how common is *this* form" via `wordfreq`
  (the `ingest` extra since phase 6, when it became a build input). Unknown forms
  are omitted rather than stored as `0.0`: `wordfreq` returns 0.0 for both
  "unknown" and "vanishingly rare", so a missing key means no frequency, never
  frequency zero. Distinct from `staging.frequency`, which stages a top-N list
  for exploration. A pt word wordfreq has no count for, but that the unranked-word
  review bucketed, gets a stand-in before `enrich` (`with_bucket_zipf`: common 3.5,
  uncommon 2.5, rare 1.5), so its band follows the review rather than the mid-scale
  default; a real count always wins over the stand-in. `_build.json` records the
  stand-ins applied and the stale rows under `commonness_buckets`.
- **`enrich`** is the pure phase-6 core; see
  [Frequency and complexity](#frequency-and-complexity-phase-6).
- **`build_initial`** wires it together: transform (with the slug qualifiers),
  apply the member-form and closed-class drops, the concept and sense additions, the
  inflected forms, the gloss
  overrides, the gloss backfill and the example sentences, enrich, tag the topics, apply the
  look-alikes and the best-sense pins, write each table through the codec with its
  tags, write the manifest, then carve and (optionally) write a sample slice. Thin
  notebooks under `notebooks/lexicon_ingest/` drive it.
- **`carve_sample`** picks the slice. It **ranks** rather than taking the first N
  by id (phase 05.59): most languages first, then having an example, then id
  ascending. Id order was stable but arbitrary, and on the real corpus it yielded
  a seed of `15 May Organization` / `1530s` - valid, and useless to the
  consumers the slice exists for. The id tiebreak keeps the slice deterministic
  across rebuilds, and a build where nothing is rich falls back to id order with
  no special case. The slice stays closed: a sense survives only if its concept
  and lemma do, an edge only if both endpoints do.

The optional LLM granularity-collapse pass (over-fine WordNet senses ->
learner granularity) is a deferred seam: the deterministic OMW-as-is output is
the default and the only thing the build produces today.

#### Frequency and complexity (phase 6)

`ingestion.enrich` fills the per-sense signals phase 2 defined and left empty,
plus `Concept.commonness`. It runs **inside the build**, for two independent
reasons: a rebuild regenerates every column, so anything computed post hoc into
the Parquet is silently reverted by the next `build_initial` (the lesson of phase
05.58), and the SemCor counts are keyed on the ILI grouping, which the corpus does
not persist - upstream of the write is the only place the join can happen at all.
The module itself is pure: both inputs are passed in, so the math is testable
without `wordfreq` or `wn`.

- **Token frequency** is language-level - how common a *form* is - so it is the
  lemma's Zipf value, copied onto each of its senses.
- **Sense frequency** splits that across the lemma's senses, in **linear
  frequency space**, never on the log-scaled Zipf: `zipf_to_linear`, apportion,
  `linear_to_zipf` back. Weights are the concepts' SemCor totals, Laplace
  smoothed so a sense SemCor never tagged keeps a floor instead of collapsing to
  zero.
- **`frequency_is_estimated`** is set unless the sense is English, single-word,
  and carries a real SemCor count. Every non-English split borrows the English
  distribution (there is no sense-tagged corpus for the others), and every
  multiword value is composed by `wordfreq` from components rather than measured -
  20-44% of our lemmas per language, so this is not a rare footnote.
- **CEFR** blends a concept-level score (commonness, hypernym depth) with a thin
  per-language overlay (token frequency, form length) and bands it by fixed
  cutoffs. Depth is recomputed by BFS on every build rather than persisted: it is
  derived from the shipped `hypernym` and `instance_hypernym` edges, and only the
  score consumes it.
- **`cefr_is_estimated` is `True` for every sense in every language**, English
  included. Kelly (en/it) is CC-BY-NC-SA and stays validation-only, so no graded
  list is ever merged into the corpus and no band is ever a measurement.

The gate (`lexicon.quality`) guards all of it: per-language coverage stays above
`TOKEN_FREQUENCY_COVERAGE_FLOOR`, no sense carries a sense frequency without a
token frequency to split, every non-English or multiword sense is flagged
estimated, and every band is valid and flagged.

`ingestion.cefr_validation` measures the bands against a graded list and re-fits
the fitted cutoffs when the score changes, driven by the thin
`notebooks/lexicon_enrich/06_validate_cefr.ipynb`. It is careful about what Kelly
can settle. It **can** validate the ordering: rank correlation is 0.636 (en) and
0.658 (it), and the Italian figure is the meaningful one, since the cutoffs were
fitted on English alone. It **cannot** set the absolute scale, because Kelly
grades the ~7.5k most frequent words, so its own "C2" means "least frequent of
the common head" rather than "hardest word in the language".

So only the lower three cutoffs (A1/A2, A2/B1, B1/B2) are fitted to Kelly's
proportions. The upper two are set: B2/C1 at 0.50 and C1/C2 at 0.60. Fitted, they
made C2 a catch-all that held common words too (pt "hemorragia", zipf 3.57), and a
learner app's level cap could not reach them. Set higher, they keep C2 for the
rare tail. The cost, measured against Kelly: English agreement is 29.1% exact /
72.7% within one band with a mean offset of -0.50 (English words called half a
band easier than Kelly calls them), Italian 33.1% / 76.1% with +0.56 (from +1.06).
A form Kelly grades more than once keeps its easiest band, mirroring the
easiest-sense rule on our side.

#### Topics (phase 8)

`ingestion.topics` tags each concept with learner topics as a build stage, from
the committed, human-reviewed `data/curated/topics.json`:

- a **vocabulary** of 26 learner topics - the only values a concept may carry;
- a **`lexfile` map** over the WordNet lexicographer classes every concept has
  (`noun.food` -> `food`, `noun.animal` -> `animals`, `verb.motion` ->
  `movement`, ...). Classes that name a grammatical or abstract bucket rather
  than something a learner browses by (`adj.all`, `adv.all`, `noun.attribute`,
  `noun.state`, `verb.change`, ...) are deliberately unmapped: topics are a
  filter, and no topic beats a meaningless one;
- a small **`domain` map** over OMW's English `domain_topic` links, for the few
  of its 430 domains a learner would recognize (music, sport, cooking,
  medicine, ...); law, chemistry, mythology and the rest stay unmapped.
- a **`hypernym` map** from a root concept id to topics: the root and every
  concept below it through the `hypernym` and `instance_hypernym` edges
  (`relations.TAXONOMY_RELATIONS`) take the topics. It reaches what no class
  can: diseases are `noun.state` and drugs `noun.artifact`, so 14 reviewed roots
  (illness, disease, injury, infection, medicine, therapy, ...) carry `medical`
  down to them. One breadth-first walk per root over a children index;
- a **`gloss_tag` map** from a field tag to topics: a concept whose English gloss
  opens with `(<tag>)` takes them (`(pathology) ...`, `(surgery) ...`). The 20
  medical tags catch the specialist terms that sit outside the roots.

A root id the build no longer has is skipped and counted as stale in
`_build.json` under `topics` (`hypernym_roots_stale`), next to
`hypernym_root_concepts`, the concepts under each present root.

A mapping that names a topic outside the vocabulary fails the load. Topics change
only by editing the table and rebuilding, so like the curated gloss overrides
they survive every rebuild. On the 2026-11-15 five-language build 82,764 of 117,725
concepts are tagged, 2,817 of them `medical`, and 76-87% of each language's lemmas
carry a topic. The gate reports
coverage per language and concepts per topic, and fails if any concept carries a
topic the reviewed vocabulary does not list.

Mapping quality is bounded by WordNet's classes: a polysemous lemma collects the
topics of all its senses (`bank` gets seven), and small classes can surprise
(`verb.weather` held "give off" verbs, which is why it is now unmapped).
Both are reasons to review the table, not defects in the derivation. The 2026-10
review unmapped four verb classes whose members mostly do not fit their topic:
`verb.weather` (mostly shine / burn / emit verbs), `verb.competition` (mostly
fight / attack / fire, not sport), `verb.consumption` (mostly use / require /
provide) and `verb.possession` (mostly generic give / hold / find). The weather and
sport topics still come in through OMW's domain links.

#### Member forms (phase 8)

OMW gives a lemma's part of speech once per synset it appears in, and they do not
always agree. The build settles each lemma on the **majority** POS across its
synsets instead of the first one seen (4,198 POS fixes on the five-language build).
A pinned best sense overrides it (see the best-sense pins above).

Because identity keeps case and accents, the wordnets' noisy spellings of one
word would otherwise become separate lemmas. `spelling_noise_folds` maps them to
one canonical form before ids are minted:

- a non-English form with a stray capital folds to lowercase, unless one of its
  concepts has a capitalized English member (a name, an acronym): pt `Cuspir` ->
  `cuspir`, but pt `ONU` (English `UN`) keeps its capitals;
- case variants that share a concept fold to the lowercase one, else to the most
  frequent, most capitalized one (pt `Golden gate bridge` -> `Golden Gate Bridge`);
- accent variants that share a concept fold the spelling with fewer marks into the
  fullest one (es `percepcion` -> `percepción`); spellings with as many marks stay
  apart as parallel norms (pt `blasfémia` / `blasfêmia`);
- last, every pt form is respelt as the 2009 orthography reform writes it
  (`ingestion.spelling_reform.respell_pt`), because the pt wordnet predates it:
  the trema goes from *gue*, *gui*, *que*, *qui* (`freqüência` -> `frequência`),
  the open diphthongs *éi* / *ói* lose the accent in a paroxytone no other rule
  accents (`idéia` -> `ideia`, `heróico` -> `heroico`, but `papéis`, `destróier`),
  `ôo` and `êem` lose the circumflex (`vôo` -> `voo`), and a short table fixes
  the rest (`juíz` -> `juiz`, `pólo` -> `polo`). It runs after the lost-accent
  pass, which folds `ideia` into `idéia`, so both end as `ideia`. Frequency is not
  consulted, since `wordfreq` still counts many old spellings higher. `pêlo`
  "hair" keeps its accent: respelt, it would be the closed-class `pelo`.

Variants that never share a concept are different words and never fold: pt `avó` /
`avô`, es `mono` / `moño`, it `papa` / `papà`, en `State` / `state`, it `Mosca` /
`mosca`. The token frequency lookup does not lend a lowercase lemma's count to its
capitalized twin (`wordfreq` lowercases its input), so `Be` no longer inherits
*be*'s A1. Member forms that OMW joins with
`;` or `|` are split by `member_forms`, keeping only the segments tagged with the
form's own language. What is left - non-English forms of five words or more, or
over 40 characters - goes through the form review above.

#### Non-English gloss backfill (phase 8)

OMW glosses every concept in English but almost none in fr, pt or es, and only
2,122 in it. The backfill fills those gaps from the committed, reviewed
`data/curated/gloss_backfill.jsonl`, one row per (concept, language):

- `ingestion.gloss_backfill.missing_glosses` builds the worklist (every concept with
  a member word but no gloss in that language), and the `llm.gloss_translate` chain
  renders each gloss from the English one, grounded in both languages' member words,
  in Brazilian Portuguese and neutral Spanish. `check_glosses` rejects an empty
  gloss, a bare member word, the untranslated English, or a runaway length.
- Rows are accepted by sampled human review (`review_sample`, then `accept_run`);
  only `accepted` rows reach the build.
- `maintenance.apply_gloss_backfill` runs after the curated overrides and only fills
  gaps, so a source or curated gloss always wins. Each filled gloss is tagged `llm`
  in `Concept.definition_sources`.
- On the way in, `normalize_gloss` brings the text to the corpus gloss style:
  a lowercase first letter (kept capital when the English gloss starts with one,
  or for an acronym), no final period, and plain `-` and `'` in place of en/em
  dashes and typographic apostrophes. The committed rows stay as generated.

The first run (2026-10-21, `gpt-6-luna` with prompt `gloss_translate/v3`, one
OpenAI batch, about $1.87) accepted 174,315 glosses across the four languages.

#### Look-alikes: false friends and cognates (phase 11)

`lookalikes` edges come from the committed, reviewed
`data/curated/lookalikes.jsonl`. `ingestion.lookalikes` produces it in three
stages:

1. **Candidates.** `cognate_key` rewrites each form with cross-language spelling
   correspondences: *factory* and *fattoria* both key as `fatori`.
   `find_candidates` blocks and compares every single-word lemma of the target and
   known languages, and `select_candidates` keeps each target word's best few.
2. **Verification**, by one of two paths that write the same rows:
   - **Agent review**, the current path (`ingestion.lookalike_review`). The
     candidates are ordered into a worklist by usefulness, in tiers: very
     common target words first, then likely traps, then the rest by frequency.
     Agents label them in batches of 100 to 200 against the rulebook in
     [Reviewing look-alike pairs](../guides/lookalike_review.md). Hidden gold
     pairs in every batch measure their agreement; a gold pair that a re-check
     relabels leaves that pool. Every row stores the
     rulebook's hash (`prompt_sha`), so after a rule change `recheck` serves
     chosen older rows again under the current rules, the hand-written gold
     rows included. Tiers A and B (5,499
     and 6,701 pairs) are reviewed; tiers C to E are not.
   - **LLM verifier**, parked. The `llm.lookalike_verify` chain classifies each
     candidate and writes the note. `is_trap` keeps a false-friend verdict only
     when the words share a root or are spelled nearly the same, and a sampled
     review accepts the run (`accept_run`).

   Either way, each row is a `full` or `partial` false friend (with an English
   note), a `cognate`, or `unrelated` (kept as a rejected row so it is never
   reviewed twice).
3. **Build.** `build_initial` turns the accepted rows into edges
   (`apply_lookalikes`), skipping stale ones (an endpoint lemma the build no
   longer has). It tags each edge `manual` (the gold set), `agent` (a reviewed
   batch) or `llm`. Only the latest row of a pair
   counts (`load_lookalikes`), so a re-check or a newer `manual` row overrides an
   older label, and a later `unrelated` row retracts the edge. Before that,
   `drop_rare_traps` removes every false friend whose known word is under Zipf 3.3
   (`MIN_TRAP_KNOWN_ZIPF`): a learner is unlikely to know en *palaver* or *bonito*,
   so the pair misleads nobody.

The gate's `invalid_lookalike_edge` invariant checks every edge: both endpoints
exist, the endpoints are in two languages, the pair is in canonical order and not
duplicated, the kind is known, and every false friend has an English note.

The yardstick is a 1000-pair hand-reviewed gold set,
`data/curated/lookalike_gold.jsonl`: 200 curated pairs (known traps, cognates and
coincidences) and 800 drawn from the selected candidates (`GoldPair.origin`).
`score_against_gold` measures against it.

#### Example sentences (phase 9)

OMW carries example sentences for en (32.9k concepts) and a few it ones only.
The other languages take theirs from the committed
`data/curated/example_sentences.jsonl`. Each row holds a concept id, the
language, the lemma the sentence uses (a review aid), the sentence, and an
English translation. `maintenance.apply_example_sentences` appends the accepted
rows to `Concept.examples` at build time, after the gloss backfill, and never
adds the same sentence twice. Like the other curated inputs, rows match on
`concept_key`, so a re-slug does not make them stale.

The first ten rows (2026-10-22, four pt, three es, three fr) are hand-written to
prove the path end to end. They are not a scaled-up set.

#### Provenance column

The provenance tag lives **on disk only**: the codec writes it as an extra
`source` Parquet column when `_dump_table` is given parallel `sources=`, and
always drops it on load so it never reaches the thin pydantic models (the same
trick as the computed `id`). It is the one lightweight seam the deferred
re-ingestion merge needs - refresh machine rows, preserve hand-curated `manual`
ones - and it keeps the runtime store (which loads through the codec) untouched.

### Stage 0 dataset staging (phase 5.54)

Separate from the build, `ingestion.staging` pulls the enrichment-candidate
datasets into a read-only cache under `data/_raw/lexicon/staging/` so the
phase-5.54 exploration notebooks read clean inputs. Staging never writes the
source-of-truth Parquet; it only fills the gitignored cache and a `_staging.json`
manifest that records each dataset's source, version, and **license** (so the
licensing posture, summed up in the [dataset card](dataset_card.md), is auditable from
the cache alone). Each adapter follows the
`sources` discipline: network and optional-dependency work is isolated in the
impure functions, while the parsers, query builders, and the lemma index are pure
and unit-tested.

- **`staging.tatoeba`** - `download_tatoeba_sentences` fetches the per-language
  sentence export (HTTPS, isolated); `parse_tatoeba_tsv` and
  `build_lemma_sentence_index` are pure. The index is a **sense-blind** lemma-only
  join (word-boundary, accent-insensitive, capped per lemma), so it is for
  examples only - never glosses.
- **`staging.frequency`** - `stage_frequency_list` writes per-language
  `(word, rank, zipf)` via `wordfreq` (the lazy `enrich` extra; absence raises
  `EnrichDependencyMissingError`). This is the language-level frequency signal,
  distinct from concept commonness.
- **`staging.wikidata`** - the public SPARQL endpoint is throttled (a global count
  returns HTTP 429), so the viable source is the **CC0 lexeme dump**:
  `download_lexeme_dump` streams the ~590 MB `latest-lexemes.json.gz` (creating its
  dir, skipping if present), then `stream_lexeme_dump` / `parse_lexeme_dump_records`
  / `stage_wikidata_lexeme_dump` write per-language tables with exact counts.
  `probe_wikidata_lexemes` stays as a gentle SPARQL fallback (backs off on 429,
  count off by default).
- **`staging.cefr`** - graded lists for **validation only** (never merged, so even
  share-alike / non-commercial is fine). `download_cefr_source` fetches and parses a
  registered source by name; the Kelly en/it `.xls` lists are read via `xlrd` (their
  per-language sheets differ - en is `Word`/`CEFR`, it is `Lemma`/`Points`).
  `KNOWN_CEFR_SOURCES` records each candidate (Kelly en/it CC-BY-NC-SA, Oxford
  guidance-only, the pt/es/fr gap); `download_cefr_list` handles any delimited
  (CSV/TSV) URL and `stage_cefr_list` a local file.

`omw_cili_staged_records` records the OMW backbone and CILI resource (already
staged by `acquire.download_omw`) in the same manifest. The thin
`notebooks/lexicon_enrich/00_stage.ipynb` wires the calls and writes the manifest.

Five topic notebooks (`notebooks/lexicon_enrich/01_examples` ..
`05_complexity`) read that staged cache plus the OMW wordnets and end each in a
findings cell. They are exploration only (they use the `enrich` extra's `pandas`
/ `matplotlib`, never imported by the package) and back the phase-5.54 decisions:
OMW examples / definitions / lexfile / relations are carried on the English
synset but every synset is 100% ILI-linked, so they propagate to the concept for
free; SemCor concept commonness correlates with per-language frequency (en 0.47,
predicts es 0.34 / it 0.49); and lemma frequency is the strongest difficulty
signal against Kelly CEFR (-0.66), with the concept-level call holding in 87% of
en->it cases. See [`05.54_data_enrich.md`](https://github.com/Pitrified/lang-tools/blob/main/scratch_space/09_concept_model/05.54_data_enrich/05.54_data_enrich.md).
