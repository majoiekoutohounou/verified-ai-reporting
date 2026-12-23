"""Turn the hospital files into a small table of approved figures."""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FILES = {
    "2026-11": ("November-2026-CSV-Y76asW.csv", 30),
    "2026-10": ("October-2026-CSV-WD35qg.csv", 31),
    "2025-11": ("Monthly-AE-Nov-25-CSV-revised.csv", 30),
}
NOW, PREVIOUS, LAST_YEAR = FILES


def read(period):
    """Read one month and refuse it if its own total does not add up."""
    df = pd.read_csv(ROOT / "data" / FILES[period][0])
    is_total = df["Org Code"].eq("TOTAL")
    rows, total = df[~is_total], df[is_total]
    if len(total) != 1:
        raise ValueError(f"{period}: expected one TOTAL row, found {len(total)}")
    if rows["Org Code"].duplicated().any():
        raise ValueError(f"{period}: a hospital appears twice")
    numbers = rows.select_dtypes("number")
    if numbers.isna().any().any() or (numbers < 0).any().any():
        raise ValueError(f"{period}: missing or negative values")
    if not (numbers.sum() == total[numbers.columns].iloc[0]).all():
        raise ValueError(f"{period}: hospitals do not add up to the TOTAL row")
    return rows


def visits(d, kind, prefix):
    names = {"1": ("Type 1", "Type 1"), "2": ("Type 2", "Type 2"),
             "3": ("Other A&E Department" if prefix == "A&E attendances" else "Other Department", "Other Department")}
    walk_in, booked = names[kind]
    return d[f"{prefix} {walk_in}"] + d[f"{prefix} Booked Appointments {booked}"]


def measure(d):
    """Work on one hospital or on the sum of all of them."""
    seen = {k: visits(d, k, "A&E attendances") for k in "123"}
    late = {k: visits(d, k, "Attendances over 4hrs") for k in "123"}
    total, total_late = sum(seen.values()), sum(late.values())
    share = lambda a, b: 100 * a / b if b else None
    long_wait = d["Patients who have waited 12+ hrs from DTA to admission"]
    return {
        "attendances": total, "attendances_type1": seen["1"], "attendances_type3": seen["3"],
        "booked": sum(d[c] for c in d.index if c.startswith("A&E attendances Booked")),
        "within_4h": total - total_late,
        "within_4h_type1": seen["1"] - late["1"], "within_4h_type3": seen["3"] - late["3"],
        "share_4h": share(total - total_late, total),
        "share_4h_type1": share(seen["1"] - late["1"], seen["1"]),
        "share_4h_type3": share(seen["3"] - late["3"], seen["3"]),
        "admissions": sum(d[c] for c in d.index if "mergency admissions" in c),
        "admissions_type1": d["Emergency admissions via A&E - Type 1"],
        "wait_4h_admission": d["Patients who have waited 4-12 hs from DTA to admission"] + long_wait,
        "wait_12h_admission": long_wait,
    }


def build():
    months = {p: measure(read(p).select_dtypes("number").sum()) for p in FILES}
    facts = {}
    for m, now in months[NOW].items():
        is_share = m.startswith("share")
        f = {"unit": "%" if is_share else "count"}
        for p in FILES:
            v = months[p][m]
            f[p] = float(v) if is_share else int(v)
            if not is_share:
                f[f"{p}/day"] = float(v / FILES[p][1])
        for name, p in (("vs_previous", PREVIOUS), ("vs_last_year", LAST_YEAR)):
            # Counts are compared per day: months do not have the same length.
            f[name] = f[NOW] - f[p] if is_share else 100 * (f[f"{NOW}/day"] / f[f"{p}/day"] - 1)
            if not is_share:
                f[name + "_raw"] = 100 * (f[NOW] / f[p] - 1)
        facts[m] = f
    return facts


if __name__ == "__main__":
    facts = build()
    (ROOT / "results" / "facts.json").write_text(json.dumps(facts, indent=2) + "\n")
    for m, f in facts.items():
        print(m, {k: round(v, 2) if isinstance(v, float) else v for k, v in f.items()})
    rows = read(NOW)
    t1 = [measure(r) for _, r in rows.set_index("Org Code").select_dtypes("number").iterrows()]
    t1 = [m for m in t1 if m["attendances_type1"]]
    print("Type 1 trusts", len(t1), "at 95%", sum(m["share_4h"] >= 95 for m in t1))
