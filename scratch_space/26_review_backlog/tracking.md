# implementation tracking

A sweep of the small review open points the existing review skills cover, in one short run.
The pick and its gaps are in [`00_start.md`](00_start.md).

## Phases

One phase, run inline: the batches, then the rebuild.

## Log

Append-only. Newest at the bottom.

- 2026-12-25 : bootstrapped; generic-verb leads added to `build_lead_worklist` with a test and a
  lead rule; worklists rebuilt (61 new leads, 278 new meanings); served `r0012` (14 of 24 pairs
  plus *bruto*, 5 gold) and `f9001` (8 of 14 words); sent `l0005`, `w0080` to `w0082`, `r0012`,
  `f9001` to subagents.
- 2026-12-25 : all six batches applied and read, all accepted. `l0005`: 61 leads, 49 moved
  (*experience*, *perform*, *specify*, *establish*); `w0080` to `w0082`: 278 meanings, 62 words
  dropped (mostly pre-1990 and silent-consonant spellings), 6 forms; `r0012`: gold 5/5, 6 pairs
  full to partial, the *bruto* note rewritten; `f9001`: 5 pins, *matricola* kept, *redazione* and
  *tratto* missing their main meaning. Both meaning worklists now fully reviewed (6,987 meanings,
  178 leads). Open points updated with what is left. `make check` 634 passed. Not yet rebuilt.
- 2026-12-25 : committed `a66ed0d`; corpus rebuilt (sample seed restored and re-parquetized, as
  in folders 22 to 25); quality gate invariants PASS, the report diff is the expected shrink
  (48 pt lemmas, 108 senses, 17 look-alike edges, from the dropped words). Spot check: the cards
  now lead *experimentar* with *experience*, *executar* with *perform*, *possuir* with *own*.
  No release: version, CHANGELOG and tag untouched.
- 2026-12-25 : spun off [`27_it_cognate_gaps`](../27_it_cognate_gaps/00_start.md) (draft): the it
  cognate gaps, measured at 1,610 cards on this rebuild, with a draft rulebook for the user.
