"""Tests for the cognate-gap review: worklist, labels, batches, additions."""

from typing import TYPE_CHECKING

import pytest

from lang_tools.lexicon.concept import Concept
from lang_tools.lexicon.concept_id import concept_key
from lang_tools.lexicon.ingestion.cognate_gap_review import COGNATE_GAP_LOG_FILE
from lang_tools.lexicon.ingestion.cognate_gap_review import GOLD_FILE
from lang_tools.lexicon.ingestion.cognate_gap_review import CognateGapGold
from lang_tools.lexicon.ingestion.cognate_gap_review import CognateGapRow
from lang_tools.lexicon.ingestion.cognate_gap_review import UnknownRecheckWordError
from lang_tools.lexicon.ingestion.cognate_gap_review import apply_batch
from lang_tools.lexicon.ingestion.cognate_gap_review import build_worklist
from lang_tools.lexicon.ingestion.cognate_gap_review import gold_agreement
from lang_tools.lexicon.ingestion.cognate_gap_review import parse_labels
from lang_tools.lexicon.ingestion.cognate_gap_review import recheck_batch
from lang_tools.lexicon.ingestion.cognate_gap_review import render_batch
from lang_tools.lexicon.ingestion.cognate_gap_review import review_status
from lang_tools.lexicon.ingestion.cognate_gap_review import save_worklist
from lang_tools.lexicon.ingestion.cognate_gap_review import serve_batch
from lang_tools.lexicon.ingestion.review_batches import LabelError
from lang_tools.lexicon.ingestion.sense_additions import SENSE_ADDITIONS_FILE
from lang_tools.lexicon.ingestion.sense_additions import SenseAddition
from lang_tools.lexicon.lemma import Lemma
from lang_tools.lexicon.lemma_store import LexiconStore
from lang_tools.lexicon.maintenance import curated_path
from lang_tools.lexicon.maintenance import read_jsonl
from lang_tools.lexicon.maintenance import write_jsonl
from lang_tools.lexicon.relations import LookalikeRelation
from lang_tools.lexicon.sense import Sense

if TYPE_CHECKING:
    from pathlib import Path

C_CAREER = "c__career-occupation__0011aabbccdd"
C_PROGRESS = "c__career-progress__0022bbccddee"
C_GRADE = "c__grade-mark__0033ccddeeff"
C_NOTE = "c__note-music__0044ddeeff00"
C_OPERATE = "c__operate-run__0055eeff0011"
C_SURGERY = "c__operate-surgery__0066ff001122"
C_HOUSE = "c__house-building__0077001122aa"
C_WIND = "c__wind-air__0088112233bb"

CARREIRA = Lemma(text="carreira", language="pt", part_of_speech="noun")
NOTA = Lemma(text="nota", language="pt", part_of_speech="noun")
OPERAR = Lemma(text="operar", language="pt", part_of_speech="verb")
CASA_PT = Lemma(text="casa", language="pt", part_of_speech="noun")
VENTO = Lemma(text="vento", language="pt", part_of_speech="noun")
TARDE = Lemma(text="tarde", language="pt", part_of_speech="noun")
CARRIERA = Lemma(text="carriera", language="it", part_of_speech="noun")
VOCAZIONE = Lemma(text="vocazione", language="it", part_of_speech="noun")
NOTA_IT = Lemma(text="nota", language="it", part_of_speech="noun")
VOTO = Lemma(text="voto", language="it", part_of_speech="noun")
OPERARE = Lemma(text="operare", language="it", part_of_speech="verb")
CASA_IT = Lemma(text="casa", language="it", part_of_speech="noun")
VENTARE = Lemma(text="ventare", language="it", part_of_speech="verb")
TARDI = Lemma(text="tardi", language="it", part_of_speech="adjective")
CAREER = Lemma(text="career", language="en", part_of_speech="noun")
PROGRESS = Lemma(text="advancement", language="en", part_of_speech="noun")
GRADE = Lemma(text="grade", language="en", part_of_speech="noun")
NOTE = Lemma(text="note", language="en", part_of_speech="noun")

LEMMAS = [
    CARREIRA,
    NOTA,
    OPERAR,
    CASA_PT,
    VENTO,
    TARDE,
    CARRIERA,
    VOCAZIONE,
    NOTA_IT,
    VOTO,
    OPERARE,
    CASA_IT,
    VENTARE,
    TARDI,
    CAREER,
    PROGRESS,
    GRADE,
    NOTE,
]


def _sense(lemma: Lemma, concept_id: str, **kwargs: object) -> Sense:
    return Sense(lemma_id=lemma.id, concept_id=concept_id, **kwargs)  # type: ignore[arg-type]


def _lookalikes() -> list[LookalikeRelation]:
    cognates = [
        (CARREIRA, CARRIERA),
        (NOTA, NOTA_IT),
        (OPERAR, OPERARE),
        (CASA_PT, CASA_IT),
        (VENTO, VENTARE),
    ]
    return [
        *(
            LookalikeRelation(lemma_id_a=a.id, lemma_id_b=b.id, kind="cognate")
            for a, b in cognates
        ),
        LookalikeRelation(lemma_id_a=TARDE.id, lemma_id_b=TARDI.id, kind="partial"),
    ]


def _store() -> LexiconStore:
    """Build the pt cards with an it cognate each, most of them with a gap.

    - carreira (C1): it *carriera* lacks the card's meaning, a gap;
    - nota (A2): it *nota* lacks "grade", a gap;
    - operar (no level, a verb): it *operare* lacks the meaning, a gap;
    - casa: it *casa* has the card's meaning, no gap;
    - vento: the cognate *ventare* is a verb, the card a noun;
    - tarde: a partial false friend, not a cognate.
    """
    return LexiconStore.from_models(
        lemmas=LEMMAS,
        concepts=[
            Concept(id=C_CAREER, definitions={"en": "the occupation you train for"}),
            Concept(id=C_PROGRESS, definitions={"en": "advancement in a job"}),
            Concept(id=C_GRADE, definitions={"en": "a mark given at school"}),
            Concept(id=C_NOTE, definitions={"en": "a musical tone"}),
            Concept(id=C_OPERATE, definitions={"en": "control a machine"}),
            Concept(id=C_SURGERY, definitions={"en": "perform surgery"}),
            Concept(id=C_HOUSE, definitions={"en": "a building to live in"}),
            Concept(id=C_WIND, definitions={"en": "moving air"}),
        ],
        senses=[
            _sense(CARREIRA, C_CAREER, sense_frequency=5.0, cefr_level="C1"),
            _sense(CAREER, C_CAREER, sense_frequency=5.0),
            _sense(VOCAZIONE, C_CAREER, sense_frequency=3.0),
            _sense(CARRIERA, C_PROGRESS, sense_frequency=4.0),
            _sense(PROGRESS, C_PROGRESS, sense_frequency=4.0),
            _sense(NOTA, C_GRADE, sense_frequency=5.0, cefr_level="A2"),
            _sense(GRADE, C_GRADE, sense_frequency=5.0),
            _sense(VOTO, C_GRADE, sense_frequency=4.0),
            _sense(NOTA_IT, C_NOTE, sense_frequency=4.0),
            _sense(NOTE, C_NOTE, sense_frequency=4.0),
            _sense(OPERAR, C_OPERATE, sense_frequency=5.0),
            _sense(OPERARE, C_SURGERY, sense_frequency=4.0),
            _sense(CASA_PT, C_HOUSE, sense_frequency=5.0, cefr_level="A1"),
            _sense(CASA_IT, C_HOUSE, sense_frequency=5.0),
            _sense(VENTO, C_WIND, sense_frequency=5.0, cefr_level="A1"),
            _sense(VENTARE, C_WIND, sense_frequency=2.0),
            _sense(TARDE, C_HOUSE, sense_frequency=5.0, cefr_level="A1"),
        ],
        lookalikes=_lookalikes(),
        concept_relations=[],
        sense_relations=[],
    )


def _served(tmp_path: Path, batch: str = "g0001") -> tuple[LexiconStore, list]:
    store = _store()
    save_worklist(tmp_path, build_worklist(store))
    return store, serve_batch(tmp_path, store, batch=batch)


def _additions(data_fol: Path) -> list[SenseAddition]:
    path = curated_path(data_fol, SENSE_ADDITIONS_FILE)
    return read_jsonl(SenseAddition, path) if path.exists() else []


def test_worklist_picks_the_missing_sense_cognates_in_level_order() -> None:
    worklist = build_worklist(_store())
    # Casa has the sense, vento's cognate is a verb, tarde is no cognate.
    assert [
        (item.rank, item.target_text, item.known_text, item.cefr_level)
        for item in worklist
    ] == [
        (0, "carreira", "carriera", "C1"),
        (1, "nota", "nota", "A2"),
        (2, "operar", "operare", None),
    ]
    assert worklist[0].concept_key == concept_key(C_CAREER)
    gold_first = build_worklist(_store(), gold_pairs=[(OPERAR.id, OPERARE.id)])
    assert [item.target_text for item in gold_first] == ["operar", "carreira", "nota"]


def test_serve_reserves_and_repeats_a_pending_batch(tmp_path: Path) -> None:
    store, items = _served(tmp_path)
    assert [(item.n, item.known_text) for item in items] == [
        (1, "carriera"),
        (2, "nota"),
        (3, "operare"),
    ]
    assert serve_batch(tmp_path, store, batch="g0001") == items


def test_two_batches_never_share_a_pair(tmp_path: Path) -> None:
    store = _store()
    save_worklist(tmp_path, build_worklist(store))
    first = serve_batch(tmp_path, store, batch="g0001", size=2)
    second = serve_batch(tmp_path, store, batch="g0002", size=2)
    assert [item.known_text for item in first] == ["carriera", "nota"]
    assert [item.known_text for item in second] == ["operare"]
    assert serve_batch(tmp_path, store, batch="g0003") == []


def test_render_shows_the_card_and_the_cognates_senses(tmp_path: Path) -> None:
    _, items = _served(tmp_path)
    lines = render_batch(items).splitlines()
    assert lines[:3] == [
        "1 pt carreira (noun, C1) ~ it carriera",
        "  card meaning: the occupation you train for [en: career | it: vocazione]",
        "  it carriera senses: 1 advancement in a job [en: advancement]",
    ]
    assert "2 pt nota (noun, A2) ~ it nota" in lines
    assert "  it nota senses: 1 a musical tone [en: note]" in lines
    assert "3 pt operar (verb) ~ it operare" in lines


def test_labels_parse_both_labels() -> None:
    text = '# a comment\n1 a\n2 n # a grade is "voto"\n3 a! # formal\n4 n! # odd\n'
    labels = parse_labels("g0001", text, {1, 2, 3, 4})
    assert [labels[n].label for n in range(1, 5)] == ["a", "n", "a", "n"]
    assert [labels[n].edge_case for n in range(1, 5)] == [False, False, True, True]
    assert labels[2].reason == 'a grade is "voto"'
    assert not labels[1].reason


def test_a_bad_label_set_lists_every_problem_and_writes_nothing(
    tmp_path: Path,
) -> None:
    _served(tmp_path)
    with pytest.raises(LabelError) as error:
        apply_batch(
            tmp_path, "g0001", "1 n\n9 a\n2 s\nnope\n", guide_path=tmp_path / "g"
        )
    assert error.value.problems == [
        "item 1: n needs a reason after #",
        "item 9 is not in the batch",
        "item 2 has no known label in '2 s'",
        "unparseable line 'nope'",
        "missing item(s) 1, 2, 3",
    ]
    assert not curated_path(tmp_path, COGNATE_GAP_LOG_FILE).exists()
    assert not curated_path(tmp_path, SENSE_ADDITIONS_FILE).exists()
    # The batch is still pending, so it can be applied once fixed.
    assert serve_batch(tmp_path, _store(), batch="g0001")


def test_apply_writes_the_log_and_an_addition_for_a(tmp_path: Path) -> None:
    _, items = _served(tmp_path)
    guide = tmp_path / "guide.md"
    guide.write_text("rules")
    rows = apply_batch(
        tmp_path,
        "g0001",
        '1 a\n2 n # a grade is "voto"\n3 a! # formal\n',
        guide_path=guide,
    )
    assert [(r.known_text, r.label, r.edge_case) for r in rows] == [
        ("carriera", "a", False),
        ("nota", "n", False),
        ("operare", "a", True),
    ]
    assert rows[1].reason == 'a grade is "voto"'
    assert all(row.rulebook_sha and row.model for row in rows)
    assert rows[0].concept_key == concept_key(C_CAREER)
    logged = read_jsonl(CognateGapRow, curated_path(tmp_path, COGNATE_GAP_LOG_FILE))
    assert logged == rows
    additions = _additions(tmp_path)
    assert [(a.lemma_id, a.concept_key, a.word, a.language) for a in additions] == [
        (CARRIERA.id, concept_key(C_CAREER), "carriera", "it"),
        (OPERARE.id, concept_key(C_OPERATE), "operare", "it"),
    ]
    assert all(
        a.add and a.status == "accepted" and a.batch == "g0001" for a in additions
    )
    assert additions[0].prompt_sha == rows[0].rulebook_sha
    assert additions[1].reason == "formal"
    assert [item.target_id for item in items] == [CARREIRA.id, NOTA.id, OPERAR.id]
    # The batch is gone, and its id cannot be served again.
    with pytest.raises(FileNotFoundError):
        apply_batch(tmp_path, "g0001", "1 a\n", guide_path=guide)
    with pytest.raises(ValueError, match="already applied"):
        serve_batch(tmp_path, _store(), batch="g0001")
    assert serve_batch(tmp_path, _store(), batch="g0002") == []
    status = review_status(tmp_path)
    assert (status.worklist, status.labelled, status.batches) == (3, 3, 1)
    assert status.labels == {"a": 2, "n": 1}
    assert status.edge_cases == 1


def test_a_later_n_retracts_an_earlier_a(tmp_path: Path) -> None:
    store, _ = _served(tmp_path)
    guide = tmp_path / "none"
    apply_batch(tmp_path, "g0001", "1 a\n2 a\n3 a\n", guide_path=guide)
    items = recheck_batch(tmp_path, store, batch="g9001", words=["carreira:carriera"])
    assert [(item.n, item.known_text) for item in items] == [(1, "carriera")]
    with pytest.raises(UnknownRecheckWordError, match="casa:casa"):
        recheck_batch(tmp_path, store, batch="g9002", words=["casa:casa"])
    apply_batch(tmp_path, "g9001", "1 n # a career is a job path\n", guide_path=guide)
    additions = _additions(tmp_path)
    assert [(a.lemma_id, a.add, a.batch) for a in additions] == [
        (CARRIERA.id, True, "g0001"),
        (NOTA_IT.id, True, "g0001"),
        (OPERARE.id, True, "g0001"),
        (CARRIERA.id, False, "g9001"),
    ]
    assert additions[-1].concept_key == concept_key(C_CAREER)
    assert additions[-1].status == "accepted"
    # The later row wins in the log and in the loaded additions.
    status = review_status(tmp_path)
    assert status.labels == {"a": 2, "n": 1}
    assert status.batches == 2


def test_gold_agreement_counts_a_miss(tmp_path: Path) -> None:
    write_jsonl(
        [
            CognateGapGold(
                target_id=CARREIRA.id,
                target_text="carreira",
                known_id=CARRIERA.id,
                known_text="carriera",
                label="a",
            ),
            CognateGapGold(
                target_id=NOTA.id,
                target_text="nota",
                known_id=NOTA_IT.id,
                known_text="nota",
                label="n",
            ),
            CognateGapGold(
                target_id=CASA_PT.id,
                target_text="casa",
                known_id=CASA_IT.id,
                known_text="casa",
                label="a",
            ),
        ],
        curated_path(tmp_path, GOLD_FILE),
    )
    _served(tmp_path)
    apply_batch(
        tmp_path, "g0001", "1 n # x\n2 n # y\n3 n # z\n", guide_path=tmp_path / "none"
    )
    result = gold_agreement(tmp_path)
    # nota agrees; carriera's gold is a; casa was never labelled.
    assert (result.labelled, result.agree) == (2, 1)
    assert result.misses == ["pt carreira ~ it carriera: a -> n"]
