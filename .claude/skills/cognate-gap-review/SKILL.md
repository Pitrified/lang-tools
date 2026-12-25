---
name: cognate-gap-review
description: Review one batch of it cognates that a pt card's meaning lacks for the lang-tools lexicon, labelling whether an Italian speaker would use the cognate for the card's meaning (add it, or not) and apply the labels. Use when asked to review cognate-gap batches, or when an orchestrating session hands you a batch id (g0001, g0002, ...).
---

# Cognate-gap review: one batch

You label one batch (about 100 pairs of a pt card and its it cognate) and record the labels. The
work is pure judgement: do not explore the codebase, do not open other files than the ones named
here, and keep your final report to a few lines.

All commands run from the `lang-tools` repo root. `CLI` below stands for:

```bash
SAMPLE_API_KEY=placeholder-not-a-secret uv run --no-sync python -m lang_tools.lexicon.ingestion.cognate_gap_review_cli
```

## Steps

1. **Read the rules** in `docs/guides/cognate_gap_review.md`, once and in full. They
   define the question, the two labels, the hard cases and the label format.
2. **Get the batch:** `CLI serve --batch <id>` (the id you were given, for example `g0003`).
   Serving an id that is already reserved prints the same batch again, so it is safe to repeat.
   Each item is a line `n pt word (part of speech, level) ~ it cognate`, then the card's meaning
   (`gloss [en: ... | it: ...]`), then the cognate's current senses (`K gloss [en: ...]`), none
   of which is the card's meaning.
3. **Label every item** with `a` or `n`. Decide the clear ones quickly; spend your thought on
   cognates with an ordinary use the sense lines do not show, and on near meanings. Add `!` after
   a judgement call, and a reason after `#` on every `n`.
4. **Write the labels** to `data/work/cognate_gap_review/<id>.labels.txt`, one line per
   item, in the label format.
5. **Apply:** `CLI apply --batch <id> --labels data/work/cognate_gap_review/<id>.labels.txt`.
   If it prints `NOT APPLIED`, fix every listed problem in the labels file and run it again. Never
   edit `data/curated/` files by hand.
6. **Report** in at most four lines: the batch id, the count per label and of edge cases, and any
   problem worth a human look (a card meaning that looks wrong for the pt word, for instance).
   Do not paste the labels.

## Orchestrating several batches

A session that runs many batches keeps its own context small by handing each batch to a subagent:

- Before the first batch: `CLI worklist` writes the worklist from the built corpus, the gold pairs
  first (rebuild the corpus first when it changed). `CLI status` shows the labelled count, the
  count per label and the pending batches; `CLI gold` the agreement with the gold set.
- Pick ids in sequence (`g0001`, `g0002`, ...). Start each subagent with a prompt like: "Follow
  `.claude/skills/cognate-gap-review/SKILL.md` in `/home/pmn/repos/lang-tools` for batch
  `g0003`, then report." Run a handful at a time; reservations are locked, so parallel subagents
  never get the same pairs.
- To label pairs again after a review of the labels or a rulebook change, serve them as a
  re-check: `CLI recheck --batch g9001 --words carreira:carriera` (each pair as
  `pt_text:it_text`), then label and apply it like any batch. The new label wins, and an `n`
  on a pair that had `a` retracts the addition.
- After the batches, run `CLI status`, then commit `data/curated/cognate_gap_log.jsonl`,
  `data/curated/sense_additions.jsonl` and the label files under
  `data/work/cognate_gap_review/` (under Git LFS; add them with `git add -f`), and rebuild the
  corpus.
