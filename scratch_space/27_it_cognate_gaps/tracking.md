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
| 3  | Gold, pilot, batches | [`03_batches.md`](03_batches.md) | done |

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
- 2026-12-25 : phase 3 started ([`03_batches.md`](03_batches.md)): 25 gold labels proposed for the
  user (15 a, 10 n). Pilot `g0001` (sonnet high): 53 a, 47 n, 21 edge cases; every label read by
  the main session, all accepted. Its eight rule gaps became six rules in the rulebook (sibling
  words, a near sense, pronominal and fixed constructions, formal vs archaic, gloss over part of
  speech, gender and number), matching how the pilot labelled them.
- 2026-12-25 : batches `g0002` to `g0017` (sonnet high, `g0005` at medium): all 1,610 pairs
  labelled, 931 a, 679 n, 288 edge cases; reports and flagged items read, a sample of 20 `a` of
  `g0008` read, all accepted (`b46b43c`). Rebuilt: 929 new senses (sense additions 1,017 to
  1,946, 0 stale), seed restored and re-parquetized, gate invariants PASS; all 931 added cognates
  now show among their pt card's it words. Q3: 516 of the 923 it words changed their best sense
  (the added meaning has the higher frequency); only 3 of them are false friends, whose hint
  shows the best sense (*indiretto*, *ingannare*, *media*), all to an equal or better sense, and
  it cards are not drilled, so it stays as is. 40 card meanings flagged as wrong for the pt
  word went to `open_points.md` for a card-sense re-check. Gold still awaits the user's read.
- 2026-12-25 : the 40 card meanings flagged as wrong: 36 were never card-sense reviewed (cards whose
  meaning has several pt words sit off the sense worklist; 11,055 drill cards in all, now an open
  point). Added `sense_review_cli worklist-add`, `recheck --force` and `add --retract`, with tests
  and docs; re-check `m0012` to `m0014` (sonnet high): 22 pins, 23 drops, 11 additions, gold 6/6.
  Main-session fix: pt *cambial* (a noun) had been added to the noun "act of exchanging"; re-linked
  to "bill of exchange" (pinned) and the wrong links retracted.
- 2026-12-25 : rebuilt after the re-check (sense additions 1,957, 0 stale), gate invariants PASS,
  cards spot-checked (*sesta* "siesta", *tramar* "plot", *cambial* "bill of exchange");
  release 0.14.0 (CHANGELOG, version, local tag) for folders 26 and 27.
