"""Writes log.csv. Every case is invented. Run from the repo root: python3 src/example/make_log.py"""
import csv, pathlib, random

# case type, agent version, random cases, errors among them, flagged cases, errors among them, serious errors among them
PLAN = [("Order status", "v2", 320, 0, 12, 1, 0),
        ("Address change", "v2", 300, 2, 15, 3, 0),
        ("Invoice copy", "v1", 340, 0, 10, 0, 0),
        ("Invoice copy", "v2", 60, 0, 4, 0, 0),
        ("Small refund", "v2", 200, 9, 20, 6, 0),
        ("Cancellation", "v2", 160, 0, 14, 0, 1),
        ("Large refund", "v2", 310, 0, 25, 2, 0)]


def rows():
    rng, out = random.Random(7), []
    for kind, version, n, bad, flagged, flagged_bad, serious in PLAN:
        part = [["random", "error"]] * bad + [["random", "ok"]] * (n - bad) + [["flagged", "serious"]] * serious
        part += [["flagged", "error"]] * flagged_bad + [["flagged", "ok"]] * (flagged - flagged_bad - serious)
        rng.shuffle(part)
        out += [[kind, version, *p] for p in part]
    out.sort(key=lambda r: r[1])  # version 1 ran first
    old = sum(r[1] == "v1" for r in out)
    new = out[old:]
    rng.shuffle(new)
    return [[f"c{i:04}", *r] for i, r in enumerate(out[:old] + new, 1)]


if __name__ == "__main__":
    with open(pathlib.Path(__file__).parent / "log.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "type", "version", "picked", "result"])
        w.writerows(rows())
