---
status: in progress
---

# Phase 3 - gold, pilot and batches

## Overview

Label the 1,610 pairs of the worklist, C1 first.
Context: [`00_start.md`](00_start.md), tooling in [`02_tooling.md`](02_tooling.md).

## Plan

- **Gold proposal**: the 25 sample pairs of `00_start.md`, labelled by the main session, in
  [`03.1_gold_proposal.jsonl`](03.1_gold_proposal.jsonl) and the table below. They move to
  `data/curated/cognate_gap_gold.jsonl` once the user has read them (`00_start.md` Q4); until
  then no batch carries gold, and the main session reads the pilot by hand instead.
- **Pilot** `g0001` (100 C1 pairs, sonnet at high effort): every `a` and every `!` read by the
  main session.
- **Batches** `g0002` to `g0017`, a handful at a time; the reports and flagged items read.
- **Rebuild** and the quality gate; count the it words whose best sense moved (`00_start.md` Q3).

## Done when

- `cognate_gap_review_cli status` shows the worklist labelled.
- The corpus is rebuilt, the gate invariants PASS, and the best-sense count is logged.

## Gold proposal

| # | pt card | it cognate | card meaning | label | reason |
| - | - | - | - | - | - |
| 1 | comentar (B1) | commentare | make mention of | `a` | comment on, mention |
| 2 | insistente (C1) | insistente | repetitive and persistent | `a` |  |
| 3 | elaborar (B2) | elaborare | work out | `a` | elaborare un piano |
| 4 | fértil (B2) | fertile | intellectually productive | `a` | mente fertile |
| 5 | repentino (B2) | repentino | happening without warning or in a short space of time | `a` | written but ordinary; speech says improvviso |
| 6 | torrente (C1) | torrente | rapid simultaneous discharge of firearms | `n` | a torrent is a stream; the card meaning looks wrong for pt torrente |
| 7 | lâmina (C1) | lamina | the flat part of a tool or weapon that (usually) has a cutting edge | `a` | beside lama |
| 8 | conseguir (A2) | conseguire | attain success or reach a desired goal | `a` | conseguire un obiettivo |
| 9 | originalmente (B2) | originariamente | before now | `n` | originally, not 'before now' |
| 10 | eletrocardiograma (C2) | elettrocardiogramma | diagnostic procedure consisting of recording the activity of the heart | `a` | also the procedure in speech |
| 11 | monte (A2) | monte | a local and well-defined elevation of the land | `a` |  |
| 12 | modelar (C1) | modellare | make something, usually for a specific function | `a` |  |
| 13 | união (B2) | unione | the state of being joined or united or linked | `a` |  |
| 14 | corrigir (B2) | correggere | alter or regulate so as to achieve accuracy or conform to a standard | `a` |  |
| 15 | fiasco (C1) | fiasco | an embarrassing mistake | `n` | a failure, not a gaffe ('figuraccia') |
| 16 | concorrência (B2) | concorrente | a business relation in which two parties compete to gain customers | `n` | a competitor; competition is 'concorrenza' |
| 17 | impreciso (C1) | impreciso | having more than one possible meaning | `n` | vague, not ambiguous ('ambiguo') |
| 18 | proposição (C1) | proposizione | a proposal offered for acceptance or rejection | `n` | a clause; a proposal is 'proposta' |
| 19 | atrito (C1) | attrito | a state of conflict between persons | `a` |  |
| 20 | aprofundar (B2) | approfondire | come to understand | `n` | go deeper into, not 'come to understand' |
| 21 | ênfase (B1) | enfasi | the relative prominence of a syllable or musical note (especially with | `n` | emphasis, not a syllable's stress ('accento') |
| 22 | filamento (C2) | filamento | a very slender natural or synthetic fiber | `a` |  |
| 23 | canal (A2) | canale | conduit consisting of a long hollow object (usually cylindrical) used  | `n` | a channel; a pipe is 'tubo' |
| 24 | nota (B1) | nota | a number or letter indicating quality (especially of a student's perfo | `n` | a school grade is 'voto' |
| 25 | conveniente (B2) | conveniente | marked by suitability or rightness or appropriateness | `a` | formal 'suitable'; mostly 'worth it' |
