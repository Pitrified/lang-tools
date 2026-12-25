# implementation tracking

A card-sense review of the pt drill cards no review checked for the meaning they show.
Analysis and decisions in [`00_start.md`](00_start.md).

## Key decisions

- A1 first, all levels, a commit per level; worklist from a one-off query; no second review.

## Phases

| #  | Phase             | Plan                                 | Status      |
| -- | ----------------- | ------------------------------------ | ----------- |
| 1  | Worklist          | [`01_worklist.md`](01_worklist.md)   | done        |
| 2  | Batches by level  | [`02_batches.md`](02_batches.md)     | in progress |
| 3  | Rebuild, release  | [`03_release.md`](03_release.md)     | planned     |

Status values: draft / planned / in progress / done / superseded / discarded.

## Log

Append-only. Newest at the bottom.

- 2026-12-25 : Q1 to Q4 answered (all recommendations, run it); branch cut from `main` at 0.14.0.
  Phase 1 done: `data/work/sense_review/keys_28_pt.txt` (11,055 lemma ids, A1 first, then by
  sense frequency) appended with `worklist-add`; status 8,369/18,769, so 655 of them already had
  a best-sense row from other reviews and 10,400 are left, about 52 batches from `s0043`.
