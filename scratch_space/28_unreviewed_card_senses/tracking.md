# implementation tracking

A card-sense review of the pt drill cards no review checked for the meaning they show.
Analysis and decisions in [`00_start.md`](00_start.md).

## Key decisions

- A1 first, all levels, a commit per level; worklist from a one-off query; no second review.

## Phases

| #  | Phase             | Plan                                 | Status      |
| -- | ----------------- | ------------------------------------ | ----------- |
| 1  | Worklist          | [`01_worklist.md`](01_worklist.md)   | done        |
| 2  | Batches by level  | [`02_batches.md`](02_batches.md)     | done        |
| 3  | Rebuild, release  | [`03_release.md`](03_release.md)     | done        |

Status values: draft / planned / in progress / done / superseded / discarded.

## Log

Append-only. Newest at the bottom.

- 2026-12-25 : Q1 to Q4 answered (all recommendations, run it); branch cut from `main` at 0.14.0.
  Phase 1 done: `data/work/sense_review/keys_28_pt.txt` (11,055 lemma ids, A1 first, then by
  sense frequency) appended with `worklist-add`; status 8,369/18,769, so 655 of them already had
  a best-sense row from other reviews and 10,400 are left, about 52 batches from `s0043`.
- 2026-12-25 : wave 1, `s0043` to `s0050` (1,600 cards, A1 to B1 and the start of B2; sonnet high,
  `s0047` at medium): about 310 pins, 46 drops, 37 additions, 9 lemmas dropped (single letters,
  month abbreviations), gold 11/11 on the batches with gold. Reports, flagged items and 20 sampled
  pins read; main-session fixes: *idem* pinned to its adverb sense and the noun "ditto mark"
  retracted; *objectivo* and *actual* (pre-1990 spellings the meaning review dropped) had their
  additions retracted. Later prompts say pre-1990 spellings are `x`. Status 9,969/18,769.
- 2026-12-25 : wave 2, `s0051` to `s0058` (1,600 cards, B2): about 330 pins, 84 drops, 69 additions,
  10 lemmas dropped, gold 11/11. Reports and flagged items read, `s0057`'s 19 additions read.
  Main-session fixes: *carácter* (still pt-PT) and *saraiva* (hail) restored; the prompt's
  pre-1990 line now names spellings a variety still writes.
- 2026-12-25 : wave 3, `s0059` to `s0066` (1,600 cards, B2 into C1): about 225 pins, 55 drops,
  97 additions, 9 lemmas dropped (pre-1990 *táctica*, *correctamente*, *detective*, *adoptar*,
  *afectar*; none still written by a variety), gold 11/11. A word-class sweep over every addition of
  waves 2 and 3 found two mismatches: *invertido* kept (its card is mistyped as an adverb),
  *antecipado* moved from an adverb to the adjective "before the expected time". *elitista* (dropped
  for lack of an adjective concept) restored with the noun "an elitist".
- 2026-12-25 : wave 4, `s0067` to `s0074` (1,600 cards, C1; `s0070` at medium): about 275 pins,
  100 drops, 91 additions, 7 lemmas dropped (pre-1990 *vector*, *electricidade*, *arquitectura*;
  misspelt *rápidamente*; *csi*, *ies*, ω), gold 11/11. Word-class sweep clean. Main-session fix:
  *escoteiro* given the literal "Boy Scout member" beside the figurative "naive man".
- 2026-12-25 : wave 5, `s0075` to `s0082` (1,600 cards, C1 into C2; `s0079` at medium): about 80
  pins, 57 drops, 122 additions, 9 lemmas dropped (pre-1990 *optimismo*, *insecto*; *gill*,
  *apertura*, *kiribati*, *faraday*, *bbs*, *arão* (its frequency is the name), δ), gold 13/13.
  Word-class sweep: *minuciosamente* and *revigorante* are mistyped cards with right links.
  Main-session fix: *galopante* given the adjective "unrestrained and violent" and its "rider" dropped.
  Batches at C level keep more cards (about 170 of 200) and add more meanings than pin.
- 2026-12-25 : wave 6, `s0083` to `s0094` (2,400 cards, C2): about 160 pins, 125 drops, 213
  additions, 8 lemmas dropped (pre-1990 *dialéctica*, *objectivamente*; *karo*, *crux*, φ, γ, ρ,
  and one more), gold 13/13. The mistyped-card prompt line worked: *vagear*, *zigzaguear*,
  *engomar*, *lasciva*, *moroso*, *indubitável* now link their real class. Main-session fixes:
  *escuteiro* given the Boy Scout member, *purista* the noun "a purist". Status 18,769/18,769:
  every drill card has a card-sense review. Leftovers parked in `scratch_space/open_points.md`.
- 2026-12-25 : phase 3 - rebuilt twice (the second after restoring *idem*'s adverb link and
  dropping the remaining links of *objectivo*, *actual* and their forms). Sense additions 2,568,
  0 stale; best senses 18,757 pinned, 7 stale (lemmas the pass removed). Gate invariants PASS;
  `make check` 643 passed. Cards spot-checked at every level. CHANGELOG 0.15.0, version bump,
  tag `v0.15.0`. Folder done.
