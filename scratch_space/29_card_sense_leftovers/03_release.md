---
status: done
---

# Phase 3 - rebuild and release

## Plan

- Rebuild per `docs/guides/rebuild_corpus.md`, restore the sample seed, re-parquetize, run the
  quality gate; spot-check the re-checked cards and the new concepts.
- `scratch_space/open_points.md`: remove the leftovers section (the mistyped-card and acronym
  lines closed, the rest done here).
- CHANGELOG 0.16.0, version bump, local tag; the merge is a separate decision.

## Done when

- Gate invariants PASS; `make check` passes; the release commit and tag exist.

## What the implementation found

- The 24 new concepts carry only en members and their pt word, so their cards show no it
  translation; parked in `scratch_space/open_points.md` ("Manual concepts with no it, es or fr
  members").
