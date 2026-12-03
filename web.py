"""Write web/index.html: the cube picture of the paper, playable.

The page draws the same shapes as cubedraw.sty and turns faces
with the move tables of cube.py.  Each centre is split in two:
its left half turns the face clockwise, its right half
counterclockwise.
"""

import json
import os
import textwrap

import diagrams
import report
from cube import BASIC, PERM, SOLVED, colors, fmt

HERE = os.path.dirname(os.path.abspath(__file__))


def num(x):
    return round(x, 3)


def curve(c):
    segs = [[num(v) for q in seg[1:] for v in q] for seg in c["g"]]
    return {"s": [num(v) for v in c["s"]], "g": segs}


def shape(poly):
    if isinstance(poly, dict):
        return curve(poly)
    return [[num(x), num(y), r] for x, y, r in poly]


def data():
    shapes, labels = diagrams.flat_shapes()
    return {
        "solved": colors(SOLVED),
        "colours": {
            c: "rgb({},{},{})".format(*rgb)
            for c, rgb in diagrams.COLOURS.items()
        },
        "shapes": [[shape(p) for p in shapes[i]] for i in range(54)],
        "frame": shape(diagrams.frame()),
        "outlines": [shape(p) for p in diagrams.outlines()],
        "labels": {
            f: [num(x), num(y)] for f, (x, y) in labels.items()
        },
        "perms": {m: list(PERM[(m, 1)]) for m in BASIC},
        "cases": cases(),
    }


def cases():
    out = []
    for letter, n, length, (
        case,
        painted,
        toks,
    ) in report.appendix_cases():
        out.append(
            {
                "g": letter,
                "n": n,
                "len": length,
                "pos": list(case),
                "col": "".join(painted[s] for s in case),
                "alg": fmt(toks).split(),
            }
        )
    return out


def page():
    text = json.dumps(data(), separators=(", ", ": "))
    body = "\n".join(textwrap.wrap(text, 68, break_long_words=False))
    with open(os.path.join(HERE, "web_template.html")) as f:
        return f.read().replace("__DATA__", body)


def main():
    out = os.path.join(HERE, "web")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "index.html"), "w") as f:
        f.write(page())


if __name__ == "__main__":
    main()
