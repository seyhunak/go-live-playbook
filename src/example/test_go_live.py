"""Run from the repo root: python3 -m unittest discover -s src/example"""
import csv, math, pathlib, subprocess, sys, tempfile, unittest
import go_live as g, make_log

HERE = pathlib.Path(__file__).parent
ROWS, RULES = g.load(HERE / "log.csv", HERE / "rules.json")


def log(n, errors=0, picked="random", bad="error", version="v2", kind="A"):
    return [{"id": f"{kind}{version}{picked}{i}", "type": kind, "version": version, "picked": picked, "result": bad if i < errors else "ok"} for i in range(n)]


def rule(level=1, top=3, limit=.01):
    return {"level": level, "top": top, "limit": limit}


class Statistics(unittest.TestCase):
    def test_matches_the_direct_sum(self):
        direct = sum(math.comb(40, i) * .1 ** i * .9 ** (40 - i) for i in range(4))
        self.assertAlmostEqual(g.at_most(3, 40, .1), direct, places=12)

    def test_known_sample_sizes(self):
        self.assertEqual([g.cases_needed(x) for x in (.05, .02, .01)], [59, 149, 299])
        self.assertEqual(g.cases_needed(.01, 1), 473)

    def test_two_errors_in_300_do_not_show_one_percent(self):
        self.assertAlmostEqual(g.highest(2, 300), .0208, places=4)

    def test_limits_at_the_edges(self):
        self.assertEqual((g.lowest(0, 50), g.highest(50, 50)), (0.0, 1.0))
        self.assertAlmostEqual(1 - (1 - g.highest(0, 100)) ** 100, .95)

    def test_enough_cases_means_the_limit_is_met(self):
        for e in range(4):
            n = g.cases_needed(.02, e)
            self.assertLessEqual(g.highest(e, n), .02 + 1e-9)
            self.assertGreater(g.highest(e, n - 1), .02)


class Decisions(unittest.TestCase):
    def test_promote_only_with_enough_clean_cases(self):
        self.assertEqual(g.decide(log(298), rule(), "v2")["decision"], "HOLD")
        r = g.decide(log(299), rule(), "v2")
        self.assertEqual((r["decision"], r["to"]), ("PROMOTE", 2))

    def test_never_above_the_top_level(self):
        r = g.decide(log(5000), rule(level=1, top=1), "v2")
        self.assertEqual((r["decision"], r["to"]), ("HOLD", 1))

    def test_too_many_errors_roll_back_one_level(self):
        r = g.decide(log(200, 9), rule(level=2, limit=.02), "v2")
        self.assertEqual((r["decision"], r["to"]), ("ROLL BACK", 1))

    def test_shadow_has_nowhere_lower_to_go(self):
        r = g.decide(log(200, 60), rule(level=0), "v2")
        self.assertEqual((r["decision"], r["to"]), ("HOLD", 0))

    def test_flagged_cases_do_not_count_towards_the_rate(self):
        self.assertEqual(g.decide(log(5000, picked="flagged"), rule(), "v2")["decision"], "HOLD")

    def test_one_serious_error_beats_any_average(self):
        for picked in ("random", "flagged"):
            rows = log(5000) + log(1, 1, picked, "serious", kind="B")
            self.assertEqual(g.decide(rows, rule(), "v2")["decision"], "ROLL BACK")

    def test_a_new_version_starts_from_zero(self):
        r = g.decide(log(5000, version="v1") + log(60), rule(level=2), "v2")
        self.assertEqual((r["decision"], r["n"], r["old"]), ("ROLL BACK", 60, 5000))
        self.assertEqual(g.decide(log(5000, version="v1") + log(60), rule(level=3), "v2")["to"], 1)
        self.assertEqual(g.decide(log(5000, version="v1") + log(60), rule(level=1), "v2")["decision"], "HOLD")

    def test_no_cases_is_a_hold(self):
        self.assertEqual(g.decide([], rule(), "v2")["decision"], "HOLD")


class Input(unittest.TestCase):
    def test_bad_rows_are_errors(self):
        good, rules = log(1)[0], {"version": "v2", "types": {"A": rule()}}
        for change in ({"result": "eror"}, {"picked": "chosen"}, {"type": "B"}, {"version": ""}):
            with self.assertRaises(ValueError):
                g.decide_all([{**good, **change}], rules)
        with self.assertRaises(ValueError):
            g.decide_all([good, good], rules)

    def test_bad_rules_are_errors(self):
        for bad in (rule(level=2, top=1), rule(top=4), rule(limit=1)):
            with self.assertRaises(ValueError):
                g.decide_all([], {"version": "v2", "types": {"A": bad}})


class Example(unittest.TestCase):
    def test_log_is_what_make_log_writes(self):
        self.assertEqual([[r[c] for c in g.COLUMNS] for r in ROWS], make_log.rows())

    def test_the_decisions_in_the_playbook(self):
        got = {k: (r["decision"], r["to"]) for k, r in g.decide_all(ROWS, RULES).items()}
        self.assertEqual(got, {"Order status": ("PROMOTE", 2), "Address change": ("HOLD", 1), "Invoice copy": ("ROLL BACK", 1),
                               "Small refund": ("ROLL BACK", 1), "Cancellation": ("ROLL BACK", 0), "Large refund": ("HOLD", 1)})


class Commands(unittest.TestCase):
    def run_script(self, *args):
        return subprocess.run([sys.executable, str(HERE / "go_live.py"), *map(str, args)], capture_output=True, text=True)

    def test_report_and_sizes(self):
        self.assertIn("11 errors in 1,690 random cases = 0.65%", self.run_script().stdout)
        self.assertIn("299", self.run_script("--sizes").stdout)

    def test_a_broken_log_stops_with_a_message(self):
        with tempfile.TemporaryDirectory() as d:
            f = pathlib.Path(d) / "log.csv"
            f.write_text("id,type,version,picked,result\n1,Order status,v2,random,fine\n", encoding="utf-8")
            r = self.run_script("--log", f)
            self.assertEqual(r.returncode, 1)
            self.assertIn("line 2: result must be one of", r.stderr)
            self.assertNotIn("Traceback", r.stderr)


if __name__ == "__main__":
    unittest.main()
