---
status: done
---

# Phase 2 - the it batch and its rows

## Overview

One sonnet subagent names the it words of the 90 manual concepts; the main session reads its
output and applies it. Context: [`00_start.md`](00_start.md); depends on
[`01_no_pin.md`](01_no_pin.md).

## Plan

- Write `02.1_concepts.tsv` here: concept key, slug, lexfile, en gloss, en members, pt members,
  for the 90 rows.
- The subagent writes `02.2_it_words.tsv`: concept key, it word (base form), `pin` or `link`,
  a short reason. Rules in its prompt: base forms only; several words when Italian has several for the
  meaning (*potere*, and *riuscire* only where it fits the gloss); no row when it has no word; `pin` when the concept is the word's everyday meaning or the word is new to the corpus,
  `link` otherwise; check the word's current card with `sense_review_cli concepts` or the card
  lookup before choosing. It runs no write command.
- Main-session review: every closed-class row (pronouns, articles, prepositions, conjunctions,
  modals), a sample of the rest, the pins on existing words one by one.
- Apply with a loop: `sense_review_cli add --language it --word W --key K --reason R`, with
  `--no-pin` on `link` rows.

## Done when

- The rows are applied and committed with the TSVs.

## What the implementation found

- The batch wrote 141 rows (102 `pin`, 39 `link`; 94 words new to the corpus) and 3 `# none`
  concepts (*answer-key*, *two-story-house*, *go-through-procedure*: Italian uses a phrase).
  All rows read; *franchisee* (the loan; *affiliato* covers it) and *giuslavoristico* (a
  labour-law term) removed; no word pinned twice. The applied file is `02.3_it_words_applied.tsv`.
- The rows were applied in one process through `sense_review.add_sense` (the function the CLI
  calls), not 139 CLI starts.
