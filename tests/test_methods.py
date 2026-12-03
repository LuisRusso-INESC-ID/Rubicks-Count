import os
import unittest

import beginner
import certify
import cfop
import diagrams
import neutral
import petrus
import report
import roux
import solver
import web
from algsets import table
from cube import SOLVED, apply


class TestTables(unittest.TestCase):
    def test_case_counts(self):
        sizes = {
            k: len(table(k)) for k in ("f2l", "oll", "pll", "cmll")
        }
        self.assertEqual(
            sizes, {"f2l": 41, "oll": 57, "pll": 21, "cmll": 43}
        )

    def test_stored_algs_have_no_rotation_inside(self):
        for kind in ("f2l", "oll", "pll", "cmll"):
            for _, _, toks in table(kind).values():
                inner = [m for m, _ in toks[:-1] if m in "xyz"]
                self.assertEqual(inner, [])


class TestCounts(unittest.TestCase):
    def test_cross(self):
        s = cfop.cross_step().summary()
        self.assertEqual(s["worst"], 8)
        self.assertAlmostEqual(s["mean"], 5.812058, places=5)

    def test_totals(self):
        self.assertEqual(
            sum(st.summary()["worst"] for st in beginner.steps()), 246
        )
        self.assertEqual(
            sum(st.summary()["worst"] for st in cfop.steps()), 87
        )
        self.assertEqual(
            sum(st.summary()["worst"] for st in petrus.steps()), 73
        )
        self.assertEqual(roux.summary("htm")[2], 78)
        self.assertEqual(roux.summary("stm")[2], 65)


class TestCertificates(unittest.TestCase):
    def test_scrambles_attain_worst_case(self):
        want = [246, 87, 73, 78, 65]
        for cert, w in zip(certify.all_certificates(), want):
            self.assertEqual(cert["total"], w)
            s = cert["state"]
            for _, _, seq in cert["rows"]:
                s = apply(s, seq)
            self.assertEqual(s, SOLVED)


class TestSolver(unittest.TestCase):
    def test_short_scrambles(self):
        for cert in certify.all_certificates():
            seq = solver.scramble(cert["state"])
            self.assertEqual(apply(SOLVED, seq), cert["state"])
            self.assertLessEqual(len(seq), 22)


class TestNeutral(unittest.TestCase):
    def test_bounds_are_attained(self):
        data = report.load_neutral()
        for name in neutral.METHOD_NAMES:
            d = data[name]
            steps = neutral.methods()[name]
            s = tuple(d["bound_state"])
            best = neutral.best_colour(steps, s)
            self.assertEqual(best, d["bound"])
            self.assertLessEqual(d["best_mean"], d["fixed_mean"])


class TestDiagrams(unittest.TestCase):
    def test_short_lines(self):
        for line in diagrams.sty().splitlines():
            self.assertLessEqual(len(line), 70, line)

    def test_web_page(self):
        page = web.page()
        for line in page.splitlines():
            self.assertLessEqual(len(line), 70, line)
        self.assertNotIn("__DATA__", page)
        with open(os.path.join(web.HERE, "web", "index.html")) as f:
            self.assertEqual(f.read(), page)


if __name__ == "__main__":
    unittest.main()
