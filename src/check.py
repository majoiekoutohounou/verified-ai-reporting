"""Check a report sentence by sentence against the approved figures.

PASS   every figure and claim is backed by the source
BLOCK  a figure, label, period, direction, unit or definition is wrong
HUMAN  the claim cannot be proved by the source: a person must decide
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOW, PREVIOUS, LAST_YEAR = "2026-11", "2026-10", "2025-11"

UP = r"\b(up|rose|risen|rise|rising|higher|increased?|grew|growth|climbed|more than in)\b"
DOWN = r"\b(down|fell|fallen|fall|falling|lower|decreased?|dropped|declined|reduced|fewer|less than in|eased|quieter)\b"
BETTER = r"\b(improved|improvement|better|strengthened)\b"
WORSE = r"\b(worsened|worse|deteriorated|weakened)\b"
CAUSE = r"\b(because|due to|thanks to|caused by|driven by|owing to|as a result|led to|explained by|pushed)\b"
FUTURE = r"\b(will|expected|forecast|likely to|next month|should (rise|fall|improve)|in december)\b"
JUDGE = r"\b(well|good|bad|poor|encouraging|worrying|excellent|strong|satisfactory|disappointing|success\w*)\b"
NUMBER = re.compile(r"(?<![\w.])(\d[\d,]*(?:\.\d+)?)\s*(million|%|percentage points?|points?)?", re.I)


def metric_of(s):
    """Which approved figure is the sentence about?"""
    t1 = re.search(r"major departments|type 1", s)
    t3 = re.search(r"urgent treatment|type 3", s)
    kind = "_type1" if t1 else "_type3" if t3 else ""
    if re.search(r"12[- ]hours?", s):
        return "wait_12h_admission"
    if re.search(r"4 hours", s) and re.search(r"(waited|waits?|waiting) (over|more than) 4|decision to admit", s):
        return "wait_4h_admission"
    if re.search(r"4[- ]hours?", s):
        return ("share_4h" if "%" in s or "share" in s or "standard" in s or "point" in s else "within_4h") + kind
    if re.search(r"emergency admissions|admitted as an emergency", s):
        return "admissions" + ("_type1" if t1 else "")
    if "booked" in s:
        return "booked"
    if re.search(r"attend|visits?|a&e was", s):
        return "attendances" + kind
    return None


def period_of(s):
    """(month described, comparison used) from the words of one clause."""
    change = None
    if re.search(r"(than|with|on|from|against|to) (in )?october|previous month|last month", s):
        change = "vs_previous"
    if re.search(r"(than|with|on|from|against|to) (in )?november 2025|year on year|previous year|a year earlier|last year", s):
        change = "vs_last_year"
    return change


def shown(text):
    return len(text.split(".")[1]) if "." in text else 0


def month_near(s, start, end):
    """The month attached to a level figure: read just after it, then before it."""
    after, before = s[end:end + 32], s[:start]
    for zone in (re.split(r"[,;]| and ", after)[0], before[-45:]):
        if "november 2026" in zone or re.search(r"\b(now|this month)\b", zone):
            return NOW
        if "october" in zone:
            return PREVIOUS
        if "november 2025" in zone or "a year earlier" in zone:
            return LAST_YEAR
    return NOW


def check(sentence, facts):
    s = sentence.lower()
    problems, unsure = [], []
    if re.search(CAUSE, s):
        unsure.append("a cause is claimed; the source holds counts, not causes")
    if re.search(FUTURE, s):
        unsure.append("a forecast is not a fact")
    if re.search(JUDGE, s):
        unsure.append("a judgement needs a named person")

    metric, change = metric_of(s), period_of(s)
    if metric is None:
        unsure.append("no approved figure matches this claim")
        return ("HUMAN", unsure)
    f = facts[metric]

    # Definitions
    if metric.startswith("wait") and not re.search(r"decision to admit|for a bed", s):
        problems.append("this wait starts at the decision to admit, and the sentence does not say so")
    if metric.startswith("wait") and re.search(r"arriv|came in|walked in", s):
        problems.append("this wait is not counted from arrival")
    if re.search(r"seen by|doctor", s) and "4h" in metric:
        problems.append("the 4-hour figure measures leaving A&E, not seeing a doctor")

    per_day = bool(re.search(r"per day|a day|daily", s))
    up, down = bool(re.search(UP, s)), bool(re.search(DOWN, s))
    good, bad = bool(re.search(BETTER, s)), bool(re.search(WORSE, s))
    if good or bad:
        more_is_better = not metric.startswith("wait")
        up, down = up or (good == more_is_better), down or (good != more_is_better)

    text = re.sub(r"\b(4|12)[- ]hours?\b", lambda m: "#" * len(m.group()), s)
    text = re.sub(r"(over|more than) 4\b", lambda m: "#" * len(m.group()), text)
    text = re.sub(r"\btype [13]\b", lambda m: "#" * len(m.group()), text)
    text = re.sub(r"\b(november|october|december) 20\d\d\b", lambda m: "#" * len(m.group()), text)
    for m in NUMBER.finditer(text):
        raw, unit = m.group(1).rstrip(","), (m.group(2) or "").lower()
        value, digits = float(raw.replace(",", "")), shown(raw)
        is_share = f["unit"] == "%"
        is_change = unit.startswith(("point", "percentage")) or (
            unit == "%" and (not is_share or bool(re.search(r"\bby\s*$", text[:m.start()]))))
        if is_change:
            if is_share and unit == "%":
                problems.append(f"{raw}%: a share changes in percentage points, not in %")
                continue
            if change is None:
                problems.append(f"{raw}: compared with what?")
                continue
            real = f[change]
            if round(abs(real), digits) != value:
                other = f.get(change + "_raw")
                if other is not None and round(abs(other), digits) == value:
                    problems.append(f"{raw}%: months of different length must be compared per day")
                else:
                    problems.append(f"{raw}{unit}: the source gives {real:+.1f}")
        else:
            month = month_near(s, m.start(), m.end())
            key = f"{month}/day" if per_day else month
            real = f.get(key, f[month])
            scaled = real / 1e6 if unit == "million" else real
            if is_share != (unit == "%"):
                problems.append(f"{raw}: wrong unit for {metric}")
            elif round(scaled, digits) != value:
                problems.append(f"{raw}: the source gives {real:,.1f} for {metric} in {month}")

    # Direction, also when no figure is given
    if up != down and change:
        real = f[change]
        if (real > 0) != up:
            problems.append(f"the direction is wrong: the source gives {real:+.1f} per day or in points")
    elif re.search(r"\bfewer\b|quieter", s) and change is None:
        problems.append("compared with what?")

    if problems:
        return ("BLOCK", problems)
    return ("HUMAN", unsure) if unsure else ("PASS", [])


def missing(report, facts_config):
    """A true report can still hide bad news: list required figures left out."""
    found = {metric_of(s.lower()) for s in sentences(report)}
    return [m for m, c in facts_config.items() if c.get("required") and m not in found]


def sentences(report):
    body = "\n".join(l for l in report.splitlines() if l.strip() and not l.startswith("#"))
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", body) if s.strip()]


def load_facts():
    return json.loads((ROOT / "results" / "facts.json").read_text())
