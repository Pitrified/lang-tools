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
| 1  | Re-check flagged      | [`01_recheck.md`](01_recheck.md)         | planned |
| 2  | Concept additions     | [`02_concepts.md`](02_concepts.md)       | planned |
| 3  | Rebuild, release      | [`03_release.md`](03_release.md)         | planned |

Status values: draft / planned / in progress / done / superseded / discarded.

## Log

Append-only. Newest at the bottom.

- 2026-12-25 : bootstrapped the folder from the open point "Card-sense leftovers from the full
  drill-card pass"; Q1 to Q4 answered (proposals read by the user, all 455 flagged cards,
  acronym point closed without a rule, 0.16.0).
