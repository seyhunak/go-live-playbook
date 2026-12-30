"""Read a log of checked cases and decide, for each case type: promote, hold or roll back.

  python3 src/example/go_live.py                               decide for the invented shop, offline
  python3 src/example/go_live.py --log my.csv --rules my.json  decide for your own agent
  python3 src/example/go_live.py --sizes                       show how many cases you need

Needs only Python 3.9 or later. Nothing leaves your computer.
"""
import argparse, csv, json, math, pathlib

HERE = pathlib.Path(__file__).parent
LEVELS = ["Shadow", "Assisted", "Tiered", "Sampled"]
CONFIDENCE = .95
COLUMNS = ["id", "type", "version", "picked", "result"]
ALLOWED = {"picked": ("random", "flagged"), "result": ("ok", "error", "serious")}


def at_most(k, n, p):
    """Chance of k errors or fewer in n cases if the true error rate is p."""
    if p <= 0 or k >= n:
        return 1.0
    if p >= 1:
        return 0.0
    log = lambda i: math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * math.log(p) + (n - i) * math.log1p(-p)
    return min(1.0, math.fsum(math.exp(log(i)) for i in range(k + 1)))


def highest(errors, n, confidence=CONFIDENCE):
    """Highest error rate that the sample does not rule out (exact binomial, one-sided)."""
    if errors >= n:
        return 1.0
    lo, hi = errors / n, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if at_most(errors, n, mid) > 1 - confidence else (lo, mid)
    return hi


def lowest(errors, n, confidence=CONFIDENCE):
    """Lowest error rate that the sample does not rule out (exact binomial, one-sided)."""
    return 0.0 if errors == 0 else 1 - highest(n - errors, n, confidence)


def cases_needed(limit, errors=0, confidence=CONFIDENCE):
    """Fewest random cases that show the error rate is below the limit, with this many errors in them."""
    n = errors + 1
    while at_most(errors, n, limit) > 1 - confidence:
        n += 1
    return n


def check(rows, rules):
    """A typo in the log is an error, never a silent pass."""
    seen = set()
    for i, r in enumerate(rows, 2):
        if any(not r.get(c) for c in COLUMNS):
            raise ValueError(f"line {i}: every row needs {', '.join(COLUMNS)}")
        for c, allowed in ALLOWED.items():
            if r[c] not in allowed:
                raise ValueError(f"line {i}: {c} must be one of {', '.join(allowed)}, not {r[c]!r}")
        if r["type"] not in rules["types"]:
            raise ValueError(f"line {i}: no rule for the case type {r['type']!r}")
        if r["id"] in seen:
            raise ValueError(f"line {i}: the case {r['id']} appears twice")
        seen.add(r["id"])
    for name, t in rules["types"].items():
        if not (isinstance(t["level"], int) and isinstance(t["top"], int) and 0 <= t["level"] <= t["top"] < len(LEVELS)):
            raise ValueError(f"{name}: level and top must be whole numbers from 0 to 3, and level cannot be above top")
        if not 0 < t["limit"] < 1:
            raise ValueError(f"{name}: the limit must be between 0 and 1, for example 0.01 for 1%")


def decide(rows, rule, version):
    """Decide for one case type. The order of the rules matters: safety first, promotion last."""
    now = [r for r in rows if r["version"] == version]
    sample = [r for r in now if r["picked"] == "random"]
    n, errors = len(sample), sum(r["result"] != "ok" for r in sample)
    serious = sum(r["result"] == "serious" for r in now)
    level, limit = rule["level"], rule["limit"]
    out = {"n": n, "errors": errors, "serious": serious, "old": len(rows) - len(now), "level": level, "limit": limit,
           "low": lowest(errors, n) if n else 0.0, "high": highest(errors, n) if n else 1.0}
    down = lambda why: {**out, "decision": "ROLL BACK" if level else "HOLD", "to": max(0, level - 1), "why": why}
    if serious:
        return down(f"{serious} serious error{'s' * (serious > 1)}: find the cause first")
    if out["low"] > limit:
        return down(f"the error rate is at least {out['low']:.1%}, above the {limit:.0%} limit")
    if out["high"] > limit:
        more = cases_needed(limit, errors) - n
        if out["old"] and level > 1:  # a new version has to earn its freedom again
            return {**out, "decision": "ROLL BACK", "to": 1, "why": f"new version with only {n} random cases: {more} more clean cases needed"}
        return {**out, "decision": "HOLD", "to": level, "why": f"it could still be {out['high']:.1%}: {more} more clean cases needed"}
    if level == rule["top"]:
        return {**out, "decision": "HOLD", "to": level, "why": "it meets the limit, and this is the top level you allow"}
    return {**out, "decision": "PROMOTE", "to": level + 1, "why": f"the error rate is probably no higher than {out['high']:.2%}, within the {limit:.0%} limit"}


def decide_all(rows, rules):
    check(rows, rules)
    return {name: decide([r for r in rows if r["type"] == name], rule, rules["version"]) for name, rule in rules["types"].items()}


def load(log, rules):
    with open(log, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f)), json.loads(pathlib.Path(rules).read_text(encoding="utf-8"))


def main():
    ap = argparse.ArgumentParser(description="Promote, hold or roll back an agent, one case type at a time.")
    ap.add_argument("--log", default=HERE / "log.csv", help="CSV with the columns " + ", ".join(COLUMNS))
    ap.add_argument("--rules", default=HERE / "rules.json", help="JSON with the current version and a rule for each case type")
    ap.add_argument("--sizes", action="store_true", help="show how many random cases you need")
    args = ap.parse_args()
    if args.sizes:
        print("Random cases needed to show, with 95% confidence, that the error rate is below a limit\n")
        print("Limit " + "".join(f"{f'{e} error' + 's' * (e != 1):>11}" for e in range(4)))
        for limit in (.05, .02, .01, .005):
            print(f"{limit:<6.1%}" + "".join(f"{cases_needed(limit, e):>11,}" for e in range(4)))
        return
    try:
        rows, rules = load(args.log, args.rules)
        results = decide_all(rows, rules)
    except (OSError, KeyError, TypeError, ValueError) as e:
        ap.exit(1, f"Cannot decide: {e}\n")
    n, errors = sum(r["picked"] == "random" for r in rows), sum(r["picked"] == "random" and r["result"] != "ok" for r in rows)
    print(f"All types and versions together: {errors} errors in {n:,} random cases = {errors / n if n else 0:.2%}\n")
    for name, r in results.items():
        move = f"{LEVELS[r['level']]} -> {LEVELS[r['to']]}" if r["to"] != r["level"] else f"stays {LEVELS[r['level']]}"
        print(f"{name:<18}{r['decision']:<11}{move:<21}{r['errors']} of {r['n']}\n   {r['why']}")


if __name__ == "__main__":
    main()
