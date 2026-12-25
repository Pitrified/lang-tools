# implementation tracking

A review that adds the it cognates missing from a pt card's meaning as sense additions.
Analysis and decisions in [`00_start.md`](00_start.md).

## Key decisions

- Cognates only, by level; added words take their frequency place; gold of 25 read by the user
  (`00_start.md` Q1 to Q4).
- The branch is cut from `feat/26_review_backlog`, not `main`, since this folder's measurement
  and draft were committed there and `main` does not have them yet.

## Phases

| #  | Phase        | Plan                                 | Status      |
| -- | ------------ | ------------------------------------ | ----------- |
| 1  | Rulebook     | [`01_rulebook.md`](01_rulebook.md)   | done        |
| 2  | Tooling      | [`02_tooling.md`](02_tooling.md)     | done        |

Later phases (gold, pilot, batches, rebuild) are written when phase 2 closes.

Status values: draft / planned / in progress / done / superseded / discarded.

## Log

Append-only. Newest at the bottom.

- 2026-12-25 : folder picked up; branch `feat/27_it_cognate_gaps` cut from
  `feat/26_review_backlog`; phase 2 sub-plan written; the rulebook page lands with the tooling.
- 2026-12-25 : phases 1 and 2 done: `cognate_gap_review` module, CLI (with a `recheck` beyond
  the plan, for retractions), skill, rulebook page `docs/guides/cognate_gap_review.md`, 9 tests;
  `shared_meaning_review` helpers made public for reuse. `make check` 643 passed, docs build
  clean, worklist 1,610 pairs.
