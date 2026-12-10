---
status: done
---

# Phase 4 - Rebuild and release

## Overview

The corpus rebuilt with the new curated rows, and a release. Context:
[`00_start.md`](00_start.md) (Q5).

## Plan

1. Rebuild per `docs/guides/rebuild_corpus.md`; the counts of dropped links, forms, pins and
   additions against the build manifest; the seed restored if the rebuild rewrites it.
2. `make check`; `CHANGELOG.md` 0.13.0, version bump, a local tag `v0.13.0`.
3. The folder closed; the push and the merge handed back.

## Done when

- `make check` passes on the rebuilt corpus; the release commit and tag exist locally.

## What the implementation found

- The rebuild rewrote the committed sample seed (lemmas, look-alikes and senses); it was restored
  and `data/bootstrap/lexicon/` re-made from it with `parquetize_seed`, as in folders 22 to 24.
- Quality gate: no FAIL. pt lemmas 62,713 to 61,954, pt senses 151,532 to 150,216, look-alikes
  10,310 to 10,232; manifest: 2,794 member-form drops, 1,017 sense additions (0 stale), 8,373
  best-sense pins (2 stale).
- Spot checks on the rebuilt corpus: *honrado* "honourable" and *espacial* "spatial" kept a
  card after their wrong meanings were dropped; *crioulo* "creole", *Erevan* linked.
- `make check`: 633 passed, 1 skipped.
