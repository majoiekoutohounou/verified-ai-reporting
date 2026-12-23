"""The last door before signature: a fact is approved only if the source can produce it word for word."""
import csv
import json
import re
import sys

import yaml

from facts import ROOT, build
from write import catalogue, fingerprint


def gate(report, facts, config):
    allowed = {s: key for key, s in catalogue(facts).items()}
    section = report.split("## Facts", 1)[1].split("## Comment", 1)[0]
    lines = [l.strip().removeprefix("- ") for l in section.splitlines() if l.strip()]
    unknown = [l for l in lines if l not in allowed]
    present = {allowed[l] for l in lines if l in allowed}
    required = {(m, k) for m, c in config.items() if c.get("required") for k in ("level", "vs_last_year", "vs_previous")}
    stamp = re.search(r"fingerprint: `(\w+)`", report)
    return {
        "unknown_sentences": unknown,
        "missing_figures": sorted(f"{m} ({k})" for m, k in required - present),
        "source_changed": not stamp or stamp.group(1) != fingerprint(),
    }


def config():
    return yaml.safe_load((ROOT / "config" / "metrics.yml").read_text())


def compare():
    """The three test files, with the text checker and with the gate."""
    allowed, out = set(catalogue(build()).values()), {}
    for name in ("practice", "exam", "attack"):
        rows = list(csv.DictReader(open(ROOT / "eval" / f"{name}.csv"), delimiter="|"))
        checker = json.loads((ROOT / "results" / f"{name}.json").read_text())
        bad = [r for r in rows if r["expected"] != "pass"]
        out[name] = {"faulty": len(bad), "stopped_by_checker": checker["stopped"],
                     "stopped_by_gate": sum(r["sentence"] not in allowed for r in bad)}
    return out


if __name__ == "__main__":
    if len(sys.argv) > 1:
        r = gate(open(sys.argv[1]).read(), build(), config())
        print(json.dumps(r, indent=2))
        print("NOT READY" if any(r.values()) else "READY TO READ AND SIGN")
    else:
        r = compare()
        (ROOT / "results" / "comparison.json").write_text(json.dumps(r, indent=2) + "\n")
        print(json.dumps(r, indent=2))
