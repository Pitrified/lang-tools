---
status: planned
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
