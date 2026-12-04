"""Write web/index.html: the cube picture of the paper, playable,
and web/mobile.html, the picture and its buttons only.

The page draws the same shapes as cubedraw.sty and turns faces
with the move tables of cube.py.  The stickers where its arrows
start are buttons: the top corners of each side face and the
outer edges of the U and D strips.
"""

import json
import os

import algsets
import certify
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
        "cases": cases() + certificates(),
    }


def cases():
    out = []
    for letter, n, length, (
        case,
        painted,
        toks,
    ) in report.table_cases():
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


def name_of(cert):
    return f"{cert['method']}, {cert['metric'].upper()}"


def certificates():
    out = []
    for n, cert in enumerate(certify.all_certificates(), 1):
        state = cert["state"]
        painted = colors(state)
        toks, steps = [], []
        for name, cost, seq in cert["rows"]:
            seq = algsets.clean(seq)
            toks += seq
            steps.append([name, cost, fmt(seq).split()])
        out.append(
            {
                "g": "W",
                "n": n,
                "len": cert["total"],
                "name": name_of(cert),
                "pos": list(state),
                "col": "".join(painted[s] for s in state),
                "alg": fmt(toks).split(),
                "steps": steps,
            }
        )
    return out


def wrap_json(text, width):
    """Break JSON into lines at commas outside strings."""
    lines, start, last, quoted = [], 0, None, False
    for i, ch in enumerate(text):
        if ch == '"' and text[i - 1] != "\\":
            quoted = not quoted
        elif ch == "," and not quoted:
            last = i + 1
        if i - start >= width and last and last > start:
            lines.append(text[start:last].strip())
            start = last
    lines.append(text[start:].strip())
    return lines


def page():
    text = json.dumps(data(), separators=(", ", ": "))
    body = "\n".join(wrap_json(text, 68))
    with open(os.path.join(HERE, "web_template.html")) as f:
        return f.read().replace("__DATA__", body)


def main():
    out = os.path.join(HERE, "web")
    os.makedirs(out, exist_ok=True)
    text = page()
    with open(os.path.join(out, "index.html"), "w") as f:
        f.write(text)
    with open(os.path.join(out, "mobile.html"), "w") as f:
        f.write(text.replace("<body>", '<body class="mobile">'))


if __name__ == "__main__":
    main()
