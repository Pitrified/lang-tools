# implementation tracking

The calls the full card-sense pass left open: a forced re-check of the 455 cards a reviewer
flagged, concept additions for the meanings the corpus lacks, *carbohidrato* dropped, and the
open points closed. Analysis and decisions in [`00_start.md`](00_start.md).

## Key decisions

- Concept additions are proposed in this folder, read by the user, then written as
  `ConceptAddition` rows (`model: manual`) with a small script (`00_start.md` Q1).
- The re-check takes every flagged card, not only the `k!` ones (`00_start.md` Q2).

## Phases

| #  | Phase                 | Plan                                     | Status  |
| -- | --------------------- | ---------------------------------------- | ------- |
| 1  | Re-check flagged      | [`01_recheck.md`](01_recheck.md)         | done    |
| 2  | Concept additions     | [`02_concepts.md`](02_concepts.md)       | done    |
| 3  | Rebuild, release      | [`03_release.md`](03_release.md)         | done    |

Status values: draft / planned / in progress / done / superseded / discarded.

## Log

Append-only. Newest at the bottom.

- 2026-12-25 : bootstrapped the folder from the open point "Card-sense leftovers from the full
  drill-card pass"; Q1 to Q4 answered (proposals read by the user, all 455 flagged cards,
  acronym point closed without a rule, 0.16.0).
- 2026-12-25 : phase 1 - served the 455 flagged cards as forced re-checks `m0015` to `m0017`
  (152, 152, 151, plus 2 gold each); sonnet high. 353 kept, 5 pinned, 13 senses dropped, 5 lemmas
  dropped (*projectar*, *burundi*, *min*, *jan*, *fev*), 92 meanings added (*crasso* "egregious",
  *constipação* BR "constipation", *oculto* "hidden"), gold 6/6. Word-class sweep: only real-class
  fixes and words with both classes. 29 `concept` lines written to the notes files. *carbohidrato*'s
  addition retracted (Spanish spelling; its card goes at the rebuild).
- 2026-12-25 : phase 2 - the 29 concept lines looked up against every en member (and *beast*,
  *tarry*, *delay*, *bid*): none has an existing concept. Collected in
  [`02.1_proposals.md`](02.1_proposals.md), 24 recommended to add, 5 to skip; waiting for the
  user's read.
- 2026-12-25 : phase 2 - user took the recommendations: 24 `ConceptAddition` rows written
  (`model: manual`, batch `29_card_sense_leftovers`), the corpus rebuilt so they exist (concept
  additions 66 to 90, 0 stale), then the 24 pt words linked and pinned with `sense_review_cli add`.
  `docs/library/lexicon.md` names the reviewed-proposal route. Skipped: *safa*, *granel*,
  *estranhar*, *serigrafista*, *fiar*.
- 2026-12-25 : phase 3 - rebuilt (concept additions 90, sense additions 2,683, 0 stale; best
  senses 18,752 pinned, 8 stale), gate invariants PASS, `make check` 643 passed, docs build clean.
  Cards spot-checked (*pichar*, *capoeira*, *gabarito*, *licitação*, *crasso*; *carbohidrato*,
  *projectar*, *jan* gone). Open points: the leftovers section replaced by the manual-concepts
  translation gap. CHANGELOG 0.16.0, version bump, tag `v0.16.0`. Folder done.
