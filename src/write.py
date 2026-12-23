"""Write the monthly report from approved figures only.

Every sentence comes from a fixed pattern filled by code. A language model may
choose which sentences to show and in what order. It never types a figure.
"""
import hashlib
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import yaml

from facts import FILES, LAST_YEAR, NOW, PREVIOUS, ROOT, build

MONTH = {NOW: "November 2026", PREVIOUS: "October 2026", LAST_YEAR: "November 2025"}
COUNTS = {
    "attendances": "A&E attendances",
    "attendances_type1": "Attendances at major departments",
    "attendances_type3": "Attendances at urgent treatment centres",
    "booked": "Booked attendances",
    "admissions": "Emergency admissions",
    "admissions_type1": "Emergency admissions through major departments",
    "within_4h": "Patients dealt with within 4 hours of arrival",
    "within_4h_type1": "Patients dealt with within 4 hours of arrival at major departments",
    "within_4h_type3": "Patients dealt with within 4 hours of arrival at urgent treatment centres",
    "wait_4h_admission": "Waits of over 4 hours between the decision to admit and admission",
    "wait_12h_admission": "Waits of over 12 hours between the decision to admit and admission",
}
SHARES = {
    "share_4h": "Share of patients dealt with within 4 hours of arrival",
    "share_4h_type1": "Share of patients dealt with within 4 hours of arrival at major departments",
    "share_4h_type3": "Share of patients dealt with within 4 hours of arrival at urgent treatment centres",
}


def rounded(value, digits=1):
    return Decimal(repr(value)).quantize(Decimal(1).scaleb(-digits), ROUND_HALF_UP)


def change(value, unit, against):
    v = rounded(value)
    if v == 0:
        return f"unchanged from {against}"
    return f"{'up' if v > 0 else 'down'} {abs(v)}{unit} from {against}"


WORDS = yaml.safe_load((ROOT / "config" / "words.yml").read_text())


def in_words(value, against):
    """Say a change with the words the dictionary allows, figure always shown."""
    v = rounded(value)
    side = "up" if v > 0 else "down"
    for rule in WORDS:
        if rule["from"] <= abs(v) < rule["below"]:
            words = rule.get("both") or rule.get(side)
            if words:
                return f"{words} ({v:+}%) from {against}"
    return change(value, "%", against)


def catalogue(facts):
    """Every sentence the report is allowed to contain, by figure and type."""
    out = {}
    for m, name in COUNTS.items():
        f = facts[m]
        out[m, "level"] = f"{name}: {f[NOW]:,} in {MONTH[NOW]}."
        for key, p in (("vs_last_year", LAST_YEAR), ("vs_previous", PREVIOUS)):
            out[m, key] = f"{name}: {in_words(f[key], MONTH[p])}, per day."
    for m, name in SHARES.items():
        f = facts[m]
        out[m, "level"] = f"{name}: {rounded(f[NOW])}% in {MONTH[NOW]}."
        for key, p in (("vs_last_year", LAST_YEAR), ("vs_previous", PREVIOUS)):
            out[m, key] = f"{name}: {change(f[key], ' points', MONTH[p])}."
    return out


def fingerprint():
    """Changes as soon as one source file changes: the signature is then void."""
    h = hashlib.sha256()
    for name, _ in FILES.values():
        h.update((ROOT / "data" / name).read_bytes())
    return h.hexdigest()[:16]


def write(facts, chosen):
    allowed = catalogue(facts)
    lines = ["# A&E activity report, November 2026", "", "## Facts", ""]
    lines += [f"- {allowed[c]}" for c in chosen]
    lines += ["", "## Comment", "",
              "*Causes, forecasts and opinions go here, written and signed by a person.*", "",
              "Author: ____________________", "", "## Signature", "",
              f"Source fingerprint: `{fingerprint()}`. If the source files are revised, this report must be produced and signed again.", "",
              "Signed by: ____________________    Date: ______________", ""]
    return "\n".join(lines)


CHOSEN = [(m, k) for m in ("attendances", "share_4h", "share_4h_type1", "admissions", "wait_12h_admission")
          for k in ("level", "vs_last_year", "vs_previous")]

if __name__ == "__main__":
    text = write(build(), CHOSEN)
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports" / "2026-11.md").write_text(text)
    print(text)
