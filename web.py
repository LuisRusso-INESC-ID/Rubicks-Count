"""Write web/index.html: the cube picture of the paper, playable,
and the same page for the Android app, laid out in landscape.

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
import petrus
import report
from cube import BASIC, PERM, SOLVED, colors, fmt
from pieces import EDGES, slots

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
    found = report.table_cases()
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
        "cases": cases(found) + certificates(),
        "methods": methods(found),
        "slots": {
            name: slots(c) + slots(e)
            for name, (c, e) in algsets.SLOT_PIECES.items()
        },
    }


def cases(found):
    out = []
    for letter, name, length, (
        case,
        painted,
        toks,
    ) in found:
        out.append(
            {
                "g": letter,
                "id": name,
                "len": length,
                "pos": list(case),
                "col": "".join(painted[s] for s in case),
                "alg": fmt(toks).split(),
            }
        )
    return out


BEGINNER = [
    [],
    ["S1", "S2", "S3"],
    ["S4", "S5"],
    ["S6"],
    ["S7"],
    ["S8"],
    ["S9"],
]


def ids(found, letter, keep=lambda case: True):
    return [
        name
        for g, name, _, (case, _, _) in found
        if g == letter and keep(case)
    ]


def plain(title):
    return title.replace("$", "").replace("{\\times}", "\u00d7")


def orientation(goal):
    """Move the edges whose goal shows one sticker, their
    orientation, into pairs (reference sticker, other sticker)."""
    goal, pairs = list(goal), []
    for e in EDGES:
        s, t = slots(e)
        if goal[t] != "X" and goal[s] == "X":
            s, t = t, s
        if goal[s] != "X" and goal[t] == "X":
            goal[s] = "X"
            pairs.append([s, t])
    return "".join(goal), pairs


def method(name, goals, tables):
    steps = []
    for (title, goal), found in zip(goals, tables):
        if "$" in title:
            title = plain(title)
        goal, pairs = orientation(goal)
        steps.append([title, goal, found, [], pairs])
    if name == "Beginner's":
        steps[5][1] = steps[4][1]
        steps[5][3] = [slots(c) for c in report.LL_CORNERS]
    return {"name": name, "steps": steps}


def methods(found):
    ocll = ids(found, "O", petrus.edges_oriented)
    return [
        method("Beginner's", report.beginner_goals(), BEGINNER),
        method(
            "CFOP",
            report.cfop_goals(),
            [[], ids(found, "F"), ids(found, "O"), ids(found, "P")],
        ),
        method(
            "Petrus",
            report.petrus_goals(),
            [[], [], [], [], ocll, ids(found, "P")],
        ),
        method(
            "Roux",
            report.roux_goals(),
            [[], [], ids(found, "C"), [], [], []],
        ),
    ]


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
    app = os.path.join(
        HERE, "android", "app", "src", "main", "assets"
    )
    os.makedirs(app, exist_ok=True)
    with open(os.path.join(app, "index.html"), "w") as f:
        f.write(text.replace("<body>", '<body class="app">'))


if __name__ == "__main__":
    main()
