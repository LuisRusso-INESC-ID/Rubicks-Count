import os
import unittest

from cube import (SOLVED, ROTATIONS, apply, from_miup, inverse,
                  miup, mirror, parse)

HERE = os.path.dirname(__file__)


def simulate(seq):
    s = SOLVED
    out = [miup(s)]
    for t in from_miup(seq):
        s = apply(s, [t])
        letter = "WOGRBY"["ULFRBD".index(t[0])]
        if t[1] == 3:
            letter = letter.lower()
        out.append("rotation: " + letter)
        out.append(miup(s))
    return "\n".join(out) + "\n"


class TestCube(unittest.TestCase):
    def test_miup_sample_2(self):
        with open(os.path.join(HERE, "miup_sample2.txt")) as f:
            want = f.read()
        self.assertEqual(simulate("OBRoWgrYbwyGOBR"), want)

    def test_orders(self):
        for m in "ULFRBDMESrludfbxyz":
            self.assertEqual(apply(SOLVED, m + " " + m + "2 " + m),
                             SOLVED)

    def test_inverse_and_mirror(self):
        alg = "R U R' U' r' F R F' M2 y"
        s = apply(apply(SOLVED, alg), inverse(alg))
        self.assertEqual(s, SOLVED)
        sexy = parse("R U R' U'")
        self.assertEqual(mirror(sexy), parse("L' U' L U"))

    def test_rotations(self):
        self.assertEqual(len(ROTATIONS), 24)

    def test_wide_and_slice(self):
        self.assertEqual(apply(SOLVED, "r"), apply(SOLVED, "R M'"))
        self.assertEqual(apply(SOLVED, "x"),
                         apply(SOLVED, "R M' L'"))


if __name__ == "__main__":
    unittest.main()
