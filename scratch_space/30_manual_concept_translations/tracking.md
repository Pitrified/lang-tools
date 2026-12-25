# implementation tracking

it words for the 90 manual concepts, which today have only en and pt members: a `--no-pin`
option on `sense_review_cli add`, one it review batch, then the rows applied, the corpus rebuilt
and 0.17.0. Analysis and decisions in [`00_start.md`](00_start.md).

## Key decisions

- it only; es and fr stay in `scratch_space/open_points.md` (`00_start.md` Q1).
- A translation pins only when the concept is the word's everyday meaning (`00_start.md` Q2).
- The main session reads the batch output; no stop for the user (`00_start.md` Q3).

## Phases

| #  | Phase                 | Plan                                     | Status  |
| -- | --------------------- | ---------------------------------------- | ------- |
| 1  | `add --no-pin`        | [`01_no_pin.md`](01_no_pin.md)           | done    |
| 2  | it batch, apply       | [`02_it_batch.md`](02_it_batch.md)       | planned |
| 3  | Rebuild, release      | [`03_release.md`](03_release.md)         | planned |

Status values: draft / planned / in progress / done / superseded / discarded.

## Log

Append-only. Newest at the bottom.

- 2026-12-25 : bootstrapped from the open point "Manual concepts with no it, es or fr members";
  Q1 to Q4 answered (it only, `--no-pin`, main session reads, 0.17.0).
- 2026-12-25 : phase 1 - `add_sense(..., pin=False)` and `sense_review_cli add --no-pin`; test
  extended; docs and CLI docstring; `make check` 643 passed.
