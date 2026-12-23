import csv
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import facts as F
from gate import compare, config, gate
from score import score
from write import CHOSEN, WORDS, catalogue, in_words, rounded, write

pytestmark = pytest.mark.skipif(not (ROOT / "data").exists(), reason="public files not downloaded")


@pytest.fixture(scope="module")
def facts():
    return F.build()


def test_all_official_figures_match(facts):
    for r in csv.DictReader(open(ROOT / "eval" / "official_figures.csv")):
        assert float(rounded(facts[r["metric"]][r["field"]], int(r["decimals"]))) == float(r["official"]), r


def test_published_report_is_ready(facts):
    assert not any(gate((ROOT / "reports" / "2026-11.md").read_text(), facts, config()).values())


def test_one_changed_digit_is_refused(facts):
    report = write(facts, CHOSEN).replace("2,470,936", "2,470,937")
    assert gate(report, facts, config())["unknown_sentences"]


def test_hidden_bad_news_is_refused(facts):
    report = write(facts, [c for c in CHOSEN if c[0] != "wait_12h_admission"])
    assert len(gate(report, facts, config())["missing_figures"]) == 3


def test_revised_source_voids_the_report(facts, monkeypatch):
    report = write(facts, CHOSEN)
    monkeypatch.setattr("gate.fingerprint", lambda: "0" * 16)
    assert gate(report, facts, config())["source_changed"]


def test_file_that_does_not_add_up_is_refused(tmp_path, monkeypatch):
    (tmp_path / "data").mkdir()
    name = F.FILES[F.NOW][0]
    lines = (ROOT / "data" / name).read_text().splitlines()
    (tmp_path / "data" / name).write_text("\n".join(lines[:5] + lines[6:]))
    monkeypatch.setattr(F, "ROOT", tmp_path)
    with pytest.raises(ValueError, match="add up"):
        F.read(F.NOW)


@pytest.mark.parametrize("name,stopped", [("practice", 14), ("exam", 22), ("attack", 3)])
def test_published_checker_scores(name, stopped):
    assert score(name)["stopped"] == stopped


def test_comparison_is_current():
    assert compare() == json.loads((ROOT / "results" / "comparison.json").read_text())


def test_sentences_are_unique(facts):
    allowed = catalogue(facts)
    assert len(set(allowed.values())) == len(allowed)


@pytest.mark.parametrize("value,words", [
    (0.9, "almost unchanged (+0.9%)"), (-0.9, "almost unchanged (-0.9%)"), (1.0, "slightly up (+1.0%)"),
    (23.47, "up by nearly a quarter (+23.5%)"), (24.96, "up by just over a quarter (+25.0%)"),
    (-47.0, "down by nearly half (-47.0%)"), (100.0, "about doubled (+100.0%)"),
    (180.0, "more than doubled (+180.0%)"), (11.72, "up 11.7%"), (-97.0, "down 97.0%"),
])
def test_dictionary(value, words):
    assert in_words(value, "last year") == f"{words} from last year"


def test_dictionary_has_no_overlap():
    for a, b in zip(WORDS, WORDS[1:]):
        assert a["from"] < a["below"] <= b["from"]


def test_doubled_is_impossible_this_month(facts):
    assert not any("doubled" in s for s in catalogue(facts).values())
