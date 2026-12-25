---
status: in progress
---

# Phase 3 - rebuild and release

## Plan

- Rebuild per `docs/guides/rebuild_corpus.md`, restore the sample seed, re-parquetize, gate.
- Spot-check: pt cards on manual concepts list it words (*pichar*, *pode*, *eu*); the new it
  cards (*io*, *di*) and the pinned existing ones (*potere*).
- `scratch_space/open_points.md`: the manual-concepts point narrowed to es and fr.
- CHANGELOG 0.17.0, version bump, local tag; the merge is a separate decision.

## Done when

- Gate invariants PASS; `make check` passes; the release commit and tag exist.
