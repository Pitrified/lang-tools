---
status: done
---

# Phase 3 - rebuild and release

## Plan

- Rebuild per `docs/guides/rebuild_corpus.md`, restore the sample seed if rewritten, run the
  quality gate; spot-check cards of each level.
- CHANGELOG 0.15.0, version bump, local tag; the merge stays a separate decision.

## Done when

- Gate invariants PASS and the release commit and tag exist.

## What the implementation found

- The first rebuild showed *idem* with no card: `s0049` had dropped its adverb link and the
  main-session fix pinned that link without restoring it. Restored, then rebuilt again.
- *objectivo* and *actual* kept cards through their original WordNet links after their added
  meanings were retracted; those links and the same spelling's forms (*objectivos*, *objectiva*,
  *actuais*) were dropped, as the meaning review drops pre-1990 spellings.
