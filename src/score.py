"""Score the checker on a file of sentences: python src/score.py practice|exam"""
import csv
import json
import sys
from collections import Counter

from check import ROOT, check, load_facts


def score(name):
    facts = load_facts()
    rows = list(csv.DictReader(open(ROOT / "eval" / f"{name}.csv"), delimiter="|"))
    out, kinds, hit = [], Counter(), Counter()
    for r in rows:
        verdict, why = check(r["sentence"], facts)
        out.append({"id": r["id"], "expected": r["expected"], "verdict": verdict.lower(), "why": why, "sentence": r["sentence"]})
        if r["error"]:
            kinds[r["error"]] += 1
            hit[r["error"]] += verdict != "PASS"
    good = [o for o in out if o["expected"] == "pass"]
    bad = [o for o in out if o["expected"] != "pass"]
    return {
        "faulty_sentences": len(bad), "stopped": sum(o["verdict"] != "pass" for o in bad),
        "sound_sentences": len(good), "wrongly_stopped": sum(o["verdict"] != "pass" for o in good),
        "exact_verdict": sum(o["expected"] == o["verdict"] for o in out), "total": len(out),
        "by_error": {k: f"{hit[k]}/{n}" for k, n in kinds.items()},
        "differences": [o for o in out if o["expected"] != o["verdict"]],
    }


if __name__ == "__main__":
    name = sys.argv[1]
    r = score(name)
    (ROOT / "results" / f"{name}.json").write_text(json.dumps(r, indent=2) + "\n")
    print(json.dumps(r, indent=2))
