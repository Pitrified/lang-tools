"""Add the it cognates a pt card's meaning lacks, by agent review.

A pt drill card names its look-alikes, and an it cognate is often the word an
Italian speaker would use for the card: pt *carreira*, it *carriera*. But the
card's it words come from its meaning (a concept), and the cognate is often not
linked to it, so it is shown as a look-alike and never as a translation. Some
are right (pt *nota* on "a school grade" is it *voto*), some are gaps. A
reviewing agent (a Claude Code session or one of its subagents, following
``.claude/skills/cognate-gap-review/``) reads each pair, against the rules in
``docs/guides/cognate_gap_review.md``, and says whether an Italian speaker would
use the cognate for the card's meaning.

Worklist:
    `build_worklist` lists, for every pt drill card, each ``cognate`` look-alike
    in it of the card's part of speech that has no sense on the card's concept,
    one item per pair, the gold pairs first, then by the card's level
    (`LEVEL_ORDER`), then by the pt word; it is stored under the work folder,
    which is not committed, and rebuilt from the corpus.

Batches:
    `serve_batch` reserves the next unlabelled pairs, with the card's meaning
    and the cognate's current senses. `apply_batch` validates the labels and
    records each as a `CognateGapRow` in ``data/curated/cognate_gap_log.jsonl``,
    the review's own log; an ``a`` label also appends an accepted `SenseAddition`
    to ``data/curated/sense_additions.jsonl``, which the build applies.
    A later ``n`` on a pair that had ``a`` appends an ``add: false`` addition
    row, so the addition is retracted.

    `gold_agreement` compares the latest labels of the gold pairs with
    ``data/curated/cognate_gap_gold.jsonl``.

Label format:
    One line per item: the item number, the label, an optional ``!`` right after
    it for an edge case, and a reason after ``#``. ``a`` adds the cognate to the
    card's meaning, ``n`` does not and needs a reason. Blank lines and lines
    starting with ``#`` are ignored::

        1 a
        2 n # a grade is "voto"
        3 a! # formal; speech says "ottenere"
"""

from __future__ import annotations

from collections import Counter
import re
from typing import TYPE_CHECKING
from typing import Literal

from loguru import logger as lg
from pydantic import BaseModel
from pydantic import Field

from lang_tools.lexicon.concept_id import concept_key
from lang_tools.lexicon.ingestion.false_friend_meaning_review import CARD_LANGUAGE
from lang_tools.lexicon.ingestion.false_friend_meaning_review import KNOWN_LANGUAGES
from lang_tools.lexicon.ingestion.false_friend_meaning_review import SenseChoice
from lang_tools.lexicon.ingestion.lookalikes import REVIEW_MODEL
from lang_tools.lexicon.ingestion.meaning_review import LEAD_LANGUAGE
from lang_tools.lexicon.ingestion.meaning_review import LEVEL_ORDER
from lang_tools.lexicon.ingestion.meaning_review import drill_cards
from lang_tools.lexicon.ingestion.meaning_review import level_rank
from lang_tools.lexicon.ingestion.review_batches import LabelError
from lang_tools.lexicon.ingestion.review_batches import append_rows
from lang_tools.lexicon.ingestion.review_batches import guide_sha
from lang_tools.lexicon.ingestion.review_batches import locked
from lang_tools.lexicon.ingestion.review_batches import work_dir
from lang_tools.lexicon.ingestion.sense_additions import SENSE_ADDITIONS_FILE
from lang_tools.lexicon.ingestion.sense_additions import SenseAddition
from lang_tools.lexicon.ingestion.shared_meaning_review import sense_choice
from lang_tools.lexicon.ingestion.shared_meaning_review import words_line
from lang_tools.lexicon.maintenance import curated_path
from lang_tools.lexicon.maintenance import read_jsonl
from lang_tools.lexicon.maintenance import write_jsonl

if TYPE_CHECKING:
    from collections.abc import Collection
    from collections.abc import Sequence
    from pathlib import Path

    from lang_tools.lexicon.lemma_store import LexiconStore

#: Every label, one per pair.
Label = Literal["a", "n"]

#: The cognates' language.
COGNATE_LANGUAGE = "it"
#: The edge kind the review reads.
COGNATE_KINDS = ("cognate",)
#: The languages of the words shown for a meaning.
_SHOWN_LANGUAGES = KNOWN_LANGUAGES

#: The ordered worklist, under the data folder (rebuilt from the corpus).
WORKLIST_FILE = "work/cognate_gap_worklist.jsonl"
#: The hand-checked gold pairs, under ``data/curated/``.
GOLD_FILE = "cognate_gap_gold.jsonl"
#: One row per label, under ``data/curated/``.
COGNATE_GAP_LOG_FILE = "cognate_gap_log.jsonl"
#: Served, not yet applied batches live here, under the data folder (not committed).
WORK_SUBDIR = "work/cognate_gap_review"
#: Items per batch.
DEFAULT_BATCH_SIZE = 100

_LABEL_RE = re.compile(r"^([an])(!?)$")


class UnknownRecheckWordError(LookupError):
    """Raised when a re-check names a pair the review never labelled."""

    def __init__(self, words: Sequence[str]) -> None:
        """Initialize with the words that have no label.

        Args:
            words: The unknown ``pt_text:it_text`` words.
        """
        self.words = list(words)
        super().__init__(f"no label to re-check for: {', '.join(self.words)}")


class CognateGapRow(BaseModel):
    """One reviewed cognate-gap verdict (a JSONL line of the review log).

    Attributes:
        batch: The review batch that wrote the row.
        target_id: The pt word's lemma id.
        target_text: The pt word (review aid).
        known_id: The it cognate's lemma id.
        known_text: The it cognate (review aid).
        concept_key: The card's concept, the one an ``a`` row adds the cognate to.
        label: ``a`` the cognate is added to the card's meaning, ``n`` it is not.
        edge_case: The reviewer marked the item with ``!``.
        reason: The reviewer's reason.
        model: The reviewer (an agent tag or ``manual``).
        rulebook_sha: Hash of the rulebook the batch was labelled against.
    """

    batch: str
    target_id: str
    target_text: str = ""
    known_id: str
    known_text: str = ""
    concept_key: str
    label: Label
    edge_case: bool = False
    reason: str = ""
    model: str = ""
    rulebook_sha: str = ""


class CognateGapWorkItem(BaseModel):
    """One pair of the ordered worklist.

    Attributes:
        rank: Position in the worklist (0 is reviewed first).
        target_id: The pt word's lemma id.
        target_text: The pt word.
        known_id: The it cognate's lemma id.
        known_text: The it cognate.
        concept_key: The card's concept.
        cefr_level: The card's level, which orders the worklist.
    """

    rank: int
    target_id: str
    target_text: str
    known_id: str
    known_text: str
    concept_key: str
    cefr_level: str | None = None


class CognateGapGold(BaseModel):
    """One hand-checked pair of the gold set (a JSONL line).

    Attributes:
        target_id: The pt word's lemma id.
        target_text: The pt word.
        known_id: The it cognate's lemma id.
        known_text: The it cognate.
        label: The right label.
        reason: Why, for the human reading a miss.
    """

    target_id: str
    target_text: str
    known_id: str
    known_text: str
    label: Label
    reason: str = ""


class CognateGapBatchItem(BaseModel):
    """One item of a served batch.

    Attributes:
        n: The item's number in the batch, as the reviewer sees it.
        target_id: The pt word's lemma id.
        target_text: The pt word.
        part_of_speech: The pt word's part of speech.
        cefr_level: The card's level.
        concept_key: The card's concept.
        card_meaning: The card's meaning (gloss, en and it words).
        known_id: The it cognate's lemma id.
        known_text: The it cognate.
        known_senses: Every sense of the cognate (gloss and en words).
    """

    n: int
    target_id: str
    target_text: str
    part_of_speech: str | None = None
    cefr_level: str | None = None
    concept_key: str
    card_meaning: SenseChoice
    known_id: str
    known_text: str
    known_senses: list[SenseChoice] = Field(default_factory=list)


class CognateGapLabel(BaseModel):
    """One parsed label line.

    Attributes:
        label: ``a`` or ``n``.
        edge_case: The reviewer marked the item with ``!``.
        reason: Why, after ``#``.
    """

    label: Label
    edge_case: bool = False
    reason: str = ""


class GoldAgreement(BaseModel):
    """How the latest labels of the gold pairs compare with the gold set.

    Attributes:
        labelled: Gold pairs with a label.
        agree: Labels equal to the gold label.
        misses: ``"pt text ~ it text: gold -> chosen"`` for each disagreement.
    """

    labelled: int
    agree: int
    misses: list[str] = Field(default_factory=list)


class CognateGapStatus(BaseModel):
    """Progress of the review.

    Attributes:
        worklist: Pairs on the worklist.
        labelled: Worklist pairs with a label.
        labels: Label -> pairs with it (latest label per pair).
        edge_cases: Pairs whose latest label is an edge case.
        pending: Served batch ids not yet applied.
        batches: Applied batches.
    """

    worklist: int
    labelled: int
    labels: dict[str, int]
    edge_cases: int
    pending: list[str]
    batches: int


def load_gold(data_fol: Path) -> list[CognateGapGold]:
    """Read the gold set (empty when it does not exist)."""
    path = curated_path(data_fol, GOLD_FILE)
    return read_jsonl(CognateGapGold, path) if path.exists() else []


def build_worklist(
    store: LexiconStore, *, gold_pairs: Collection[tuple[str, str]] = ()
) -> list[CognateGapWorkItem]:
    """Return every it cognate of a pt drill card that lacks the card's meaning.

    A cognate is listed when it has the card's part of speech and no sense on
    the card's concept.

    Args:
        store: The lexicon store.
        gold_pairs: Gold ``(pt lemma id, cognate lemma id)`` pairs, put first so
            the first batch holds them.

    Returns:
        The worklist, ranked from 0: gold pairs first, then by the card's level
        in `LEVEL_ORDER` (no level last), then the pt word and the cognate.
    """
    found: dict[tuple[str, str], CognateGapWorkItem] = {}
    for card in drill_cards(store):
        if card.concept_id is None:
            continue
        for other, _ in store.get_lookalikes_for_lemma(
            card.lemma.id, languages=[COGNATE_LANGUAGE], kinds=COGNATE_KINDS
        ):
            if other.part_of_speech != card.lemma.part_of_speech:
                continue
            if _has_sense(store, other.id, card.concept_id):
                continue
            found[card.lemma.id, other.id] = CognateGapWorkItem(
                rank=0,
                target_id=card.lemma.id,
                target_text=card.lemma.text,
                known_id=other.id,
                known_text=other.text,
                concept_key=concept_key(card.concept_id),
                cefr_level=card.cefr_level,
            )
    gold = set(gold_pairs)
    ordered = sorted(
        found.items(),
        key=lambda entry: (
            entry[0] not in gold,
            level_rank(entry[1].cefr_level),
            entry[1].target_text,
            entry[1].known_text,
            entry[0],
        ),
    )
    lg.info(
        "Cognate-gap worklist: {} pair(s) in level order {}", len(ordered), LEVEL_ORDER
    )
    return [
        item.model_copy(update={"rank": rank}) for rank, (_, item) in enumerate(ordered)
    ]


def _has_sense(store: LexiconStore, lemma_id: str, concept_id: str) -> bool:
    """Return True when the lemma has a sense on the concept."""
    return any(s.concept_id == concept_id for s in store.senses_for_lemma(lemma_id))


def save_worklist(data_fol: Path, items: Sequence[CognateGapWorkItem]) -> Path:
    """Write the worklist under the data folder; return its path."""
    return write_jsonl(items, data_fol / WORKLIST_FILE)


def load_worklist(data_fol: Path) -> list[CognateGapWorkItem]:
    """Read the worklist (empty when it does not exist)."""
    path = data_fol / WORKLIST_FILE
    return read_jsonl(CognateGapWorkItem, path) if path.exists() else []


def parse_labels(
    batch: str, text: str, numbers: Collection[int]
) -> dict[int, CognateGapLabel]:
    """Parse and validate a batch's label lines.

    Args:
        batch: The batch id (for the error message).
        text: The label lines (see the module docstring); blank lines and ``#``
            comments are ignored.
        numbers: The item numbers the batch was served with.

    Returns:
        Item number -> label.

    Raises:
        LabelError: Listing every unparseable line, unknown or repeated number,
            unknown label, ``n`` with no reason, and missing item.
    """
    labels: dict[int, CognateGapLabel] = {}
    problems: list[str] = []
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        n, label, problem = _parse_line(line, numbers)
        if problem:
            problems.append(problem)
        if n is None or label is None:
            continue
        if n in labels:
            problems.append(f"item {n} is labelled twice")
        labels[n] = label
    missing = sorted(set(numbers) - set(labels))
    if missing:
        problems.append(f"missing item(s) {', '.join(map(str, missing))}")
    if problems:
        raise LabelError(batch, problems)
    return labels


def _parse_line(
    line: str, numbers: Collection[int]
) -> tuple[int | None, CognateGapLabel | None, str]:
    """Parse one label line into its item number, label and problem, if any."""
    body, _, reason = line.partition("#")
    words = body.split()
    if not words or not words[0].isdigit():
        return None, None, f"unparseable line {line.strip()!r}"
    n = int(words[0])
    if n not in numbers:
        return None, None, f"item {n} is not in the batch"
    match = _LABEL_RE.match(words[1]) if len(words) == 2 else None  # noqa: PLR2004
    if match is None:
        return None, None, f"item {n} has no known label in {line.strip()!r}"
    label = CognateGapLabel(
        label=match.group(1),  # type: ignore[arg-type]
        edge_case=match.group(2) == "!",
        reason=reason.strip(),
    )
    if label.label == "n" and not label.reason:
        return n, None, f"item {n}: n needs a reason after #"
    return n, label, ""


def _log_rows(data_fol: Path) -> list[CognateGapRow]:
    path = curated_path(data_fol, COGNATE_GAP_LOG_FILE)
    return read_jsonl(CognateGapRow, path) if path.exists() else []


def _latest(rows: Sequence[CognateGapRow]) -> dict[tuple[str, str], CognateGapRow]:
    """Return the latest row of each (pt lemma id, cognate lemma id) pair."""
    return {(row.target_id, row.known_id): row for row in rows}


def _pending(data_fol: Path) -> dict[str, list[CognateGapBatchItem]]:
    return {
        path.stem: read_jsonl(CognateGapBatchItem, path)
        for path in sorted(work_dir(data_fol, WORK_SUBDIR).glob("*.jsonl"))
    }


def _item(
    store: LexiconStore,
    n: int,
    target_id: str,
    known_id: str,
    *,
    require_gap: bool,
) -> CognateGapBatchItem | None:
    """Return a pair as a batch item, or None when the corpus no longer has it.

    A pair is gone when a lemma, the cognate edge or the card's meaning is
    missing, or, with ``require_gap``, when the cognate already has a sense on
    the card's concept (the corpus was rebuilt since the worklist).
    """
    target = store.get_lemma_by_id(target_id)
    known = store.get_lemma_by_id(known_id)
    card = store.lemma_card(target_id, translation_languages=_SHOWN_LANGUAGES)
    if target is None or known is None or card is None or card.concept_id is None:
        return None
    edge_exists = any(
        other.id == known_id
        for other, _ in store.get_lookalikes_for_lemma(
            target_id, languages=[COGNATE_LANGUAGE], kinds=COGNATE_KINDS
        )
    )
    if not edge_exists or (
        require_gap and _has_sense(store, known_id, card.concept_id)
    ):
        return None
    meaning = sense_choice(card, _SHOWN_LANGUAGES)
    if meaning is None:  # pragma: no cover - concept_id is set
        return None
    return CognateGapBatchItem(
        n=n,
        target_id=target.id,
        target_text=target.text,
        part_of_speech=target.part_of_speech,
        cefr_level=card.cefr_level,
        concept_key=meaning.concept_key,
        card_meaning=meaning,
        known_id=known.id,
        known_text=known.text,
        known_senses=[
            choice
            for sense_card in store.lemma_sense_cards(
                known_id, translation_languages=[LEAD_LANGUAGE]
            )
            if (choice := sense_choice(sense_card, [LEAD_LANGUAGE])) is not None
        ],
    )


def serve_batch(
    data_fol: Path,
    store: LexiconStore,
    *,
    batch: str,
    size: int = DEFAULT_BATCH_SIZE,
) -> list[CognateGapBatchItem]:
    """Reserve the next unlabelled worklist pairs as a batch.

    The batch is written under the work folder, so concurrent reviewers never
    get the same pairs, and `apply_batch` can check the labels against the items
    it showed. Serving an id that is already pending returns that batch
    unchanged. A worklist pair the corpus no longer has, or that no longer lacks
    the sense, is skipped.

    Args:
        data_fol: Project data folder.
        store: The lexicon store, for the senses.
        batch: The batch id (e.g. ``g0001``).
        size: Pairs to reserve.

    Returns:
        The batch items (empty when the worklist is done).

    Raises:
        ValueError: When the batch id was already applied.
    """
    with locked(data_fol, WORK_SUBDIR):
        pending = _pending(data_fol)
        if batch in pending:
            return pending[batch]
        logs = _log_rows(data_fol)
        if any(row.batch == batch for row in logs):
            msg = f"batch {batch} was already applied"
            raise ValueError(msg)
        taken = {(row.target_id, row.known_id) for row in logs} | {
            (item.target_id, item.known_id)
            for items in pending.values()
            for item in items
        }
        items: list[CognateGapBatchItem] = []
        for work in load_worklist(data_fol):
            if len(items) == size:
                break
            if (work.target_id, work.known_id) in taken:
                continue
            item = _item(
                store, len(items) + 1, work.target_id, work.known_id, require_gap=True
            )
            if item is not None:
                items.append(item)
        if items:
            append_rows(work_dir(data_fol, WORK_SUBDIR) / f"{batch}.jsonl", items)
            lg.info("Served batch {}: {} pair(s)", batch, len(items))
        return items


def recheck_batch(
    data_fol: Path,
    store: LexiconStore,
    *,
    batch: str,
    words: Sequence[str],
) -> list[CognateGapBatchItem]:
    """Serve already labelled pairs again, to be labelled anew.

    The batch skips the reservations: its pairs have a label already, and the
    new one wins when applied (an ``n`` retracts an earlier ``a``). Serving an
    id that is already pending returns that batch unchanged.

    Args:
        data_fol: Project data folder.
        store: The lexicon store, for the senses.
        batch: The batch id (e.g. ``g9001``).
        words: The pairs as ``pt_text:it_text`` (``carreira:carriera``).

    Returns:
        The batch items, in the order of ``words``.

    Raises:
        UnknownRecheckWordError: When a word has no label in the review log, or
            the corpus no longer has its pair.
    """
    with locked(data_fol, WORK_SUBDIR):
        path = work_dir(data_fol, WORK_SUBDIR) / f"{batch}.jsonl"
        if path.exists():
            return read_jsonl(CognateGapBatchItem, path)
        by_word: dict[str, list[tuple[str, str]]] = {}
        for pair, row in _latest(_log_rows(data_fol)).items():
            by_word.setdefault(f"{row.target_text}:{row.known_text}", []).append(pair)
        missing = [word for word in words if word not in by_word]
        if missing:
            raise UnknownRecheckWordError(missing)
        items: list[CognateGapBatchItem] = []
        gone: list[str] = []
        for word in words:
            for target_id, known_id in by_word[word]:
                item = _item(
                    store, len(items) + 1, target_id, known_id, require_gap=False
                )
                if item is None:
                    gone.append(word)
                else:
                    items.append(item)
        if gone:
            raise UnknownRecheckWordError(gone)
        append_rows(path, items)
        lg.info("Served re-check {}: {} pair(s)", batch, len(items))
        return items


def render_batch(items: Sequence[CognateGapBatchItem]) -> str:
    """Return the batch as the lines a reviewer reads."""
    lines: list[str] = []
    for item in items:
        tags = ", ".join(t for t in (item.part_of_speech, item.cefr_level) if t)
        lines.append(
            f"{item.n} {CARD_LANGUAGE} {item.target_text}"
            f"{f' ({tags})' if tags else ''} ~ {COGNATE_LANGUAGE} {item.known_text}"
        )
        lines.append(f"  card meaning: {words_line(item.card_meaning)}")
        label = f"  {COGNATE_LANGUAGE} {item.known_text} senses: "
        if not item.known_senses:
            lines.append(f"{label}(no sense)")
        for k, sense in enumerate(item.known_senses, start=1):
            lead = label if k == 1 else " " * len(label)
            lines.append(f"{lead}{k} {words_line(sense)}")
    return "\n".join(lines)


def apply_batch(
    data_fol: Path, batch: str, labels_text: str, *, guide_path: Path
) -> list[CognateGapRow]:
    """Validate a batch's labels and record them; nothing is written if one is bad.

    Every item gets a `CognateGapRow`. An ``a`` also gets an accepted
    `SenseAddition` of the cognate on the card's concept; an ``n`` (or an ``a``
    on another concept) on a pair whose latest row was an ``a`` appends the
    ``add: false`` row that retracts that addition.

    Args:
        data_fol: Project data folder.
        batch: The served batch id.
        labels_text: The reviewer's label lines.
        guide_path: The rulebook, hashed into every row.

    Returns:
        The log rows written, in item order.

    Raises:
        LabelError: When the labels do not validate.
        FileNotFoundError: When no such batch is pending.
    """
    with locked(data_fol, WORK_SUBDIR):
        path = work_dir(data_fol, WORK_SUBDIR) / f"{batch}.jsonl"
        if not path.exists():
            msg = f"no pending batch {batch} under {path.parent}"
            raise FileNotFoundError(msg)
        items = read_jsonl(CognateGapBatchItem, path)
        labels = parse_labels(batch, labels_text, {item.n for item in items})
        sha = guide_sha(guide_path)
        earlier = _latest(_log_rows(data_fol))
        log: list[CognateGapRow] = []
        additions: list[SenseAddition] = []
        for item in items:
            label = labels[item.n]
            log.append(
                CognateGapRow(
                    batch=batch,
                    target_id=item.target_id,
                    target_text=item.target_text,
                    known_id=item.known_id,
                    known_text=item.known_text,
                    concept_key=item.concept_key,
                    label=label.label,
                    edge_case=label.edge_case,
                    reason=label.reason,
                    model=REVIEW_MODEL,
                    rulebook_sha=sha,
                )
            )
            before = earlier.get((item.target_id, item.known_id))
            if (
                before is not None
                and before.label == "a"
                and (label.label == "n" or before.concept_key != item.concept_key)
            ):
                additions.append(
                    _addition(item, before.concept_key, label, batch, sha, add=False)
                )
            if label.label == "a":
                additions.append(
                    _addition(item, item.concept_key, label, batch, sha, add=True)
                )
        append_rows(curated_path(data_fol, SENSE_ADDITIONS_FILE), additions)
        append_rows(curated_path(data_fol, COGNATE_GAP_LOG_FILE), log)
        path.unlink()
        counts = Counter(row.label for row in log)
        lg.info(
            "Applied batch {}: {} pair(s) {}, {} addition row(s)",
            batch,
            len(log),
            dict(sorted(counts.items())),
            len(additions),
        )
        return log


def _addition(
    item: CognateGapBatchItem,
    key: str,
    label: CognateGapLabel,
    batch: str,
    sha: str,
    *,
    add: bool,
) -> SenseAddition:
    """Return the accepted `SenseAddition` row of the cognate on a concept."""
    return SenseAddition(
        lemma_id=item.known_id,
        concept_key=key,
        word=item.known_text,
        language=COGNATE_LANGUAGE,
        add=add,
        reason=label.reason,
        status="accepted",
        model=REVIEW_MODEL,
        prompt_sha=sha,
        batch=batch,
    )


def gold_agreement(data_fol: Path) -> GoldAgreement:
    """Compare the latest label of each labelled gold pair with the gold set."""
    latest = _latest(_log_rows(data_fol))
    agree = 0
    misses: list[str] = []
    labelled = 0
    for gold in load_gold(data_fol):
        row = latest.get((gold.target_id, gold.known_id))
        if row is None:
            continue
        labelled += 1
        if row.label == gold.label:
            agree += 1
        else:
            misses.append(
                f"{CARD_LANGUAGE} {gold.target_text} ~ {COGNATE_LANGUAGE}"
                f" {gold.known_text}: {gold.label} -> {row.label}"
            )
    return GoldAgreement(labelled=labelled, agree=agree, misses=misses)


def review_status(data_fol: Path) -> CognateGapStatus:
    """Return how far the review has come: counts per label and pending batches."""
    logs = _log_rows(data_fol)
    latest = _latest(logs)
    worklist = load_worklist(data_fol)
    listed = {(item.target_id, item.known_id) for item in worklist}
    return CognateGapStatus(
        worklist=len(worklist),
        labelled=len(listed & latest.keys()),
        labels=dict(sorted(Counter(row.label for row in latest.values()).items())),
        edge_cases=sum(row.edge_case for row in latest.values()),
        pending=sorted(_pending(data_fol)),
        batches=len({row.batch for row in logs}),
    )
