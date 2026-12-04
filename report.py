"""Compute every count and write the generated parts of the paper.

usage: python3 report.py PAPER_DIR

Writes PAPER_DIR/cubedraw.sty and PAPER_DIR/gen/*.tex, and prints
the results as JSON.
"""

import json
import os
import re
import sys

import numpy as np

import algsets
import beginner
import certify
import cfop
import diagrams
import petrus
import roux
import solver
from algsets import CROSS, F2B, SLOT_PIECES, SLOTS, invert, table
from cube import FACES, SOLVED, apply, colors, fmt, inverse, parse
from pieces import CORNERS, EDGES, htm, ref, slots

CENTRES = list(FACES)
PIECE_OF = {}
for _name in CORNERS + EDGES + CENTRES:
    for _s in slots(_name):
        PIECE_OF[_s] = _name
LL = ["UFR", "UFL", "UBL", "UBR", "UF", "UL", "UB", "UR"]


def paint(state, keep, white_ll=False):
    """Colours of state; pieces outside keep are grey."""
    col = colors(state)
    inv = invert(state)
    out = []
    for slot in range(54):
        piece = PIECE_OF[inv[slot]]
        if piece in keep:
            out.append(col[slot])
        elif white_ll and piece in LL and col[slot] == "W":
            out.append("W")
        else:
            out.append("X")
    return "".join(out)


def tt(toks):
    return "\\texttt{%s}" % fmt(toks)


def case_rows(kind, keep, white_ll=False, skip=None, mark=None):
    """Diagram, algorithm, length for each case of a table."""
    rows, label = [], algsets.names(kind)
    order = list(label.values())
    for key, (length, rank, toks) in table(kind).items():
        case = invert(apply(SOLVED, toks))
        if skip is not None and skip(case):
            continue
        painted = paint(case, keep, white_ll)
        pic = "\\cubeflat[scale=.92]{%%\n%s}" % painted
        alg = tt(toks)
        if mark is not None and mark(case):
            alg += "$^\\dagger$"
        rows.append(
            (pic, alg, length, (case, painted, toks), label[key])
        )
    return sorted(rows, key=lambda r: order.index(r[4]))


COLS = 3
RECORD = None
ALG_COL = "m{2.1cm}@{\\hspace{5pt}}L{3.05cm}"


def longtable(rows, prefix, numbers=None):
    spec = "%\n@{\\hspace{10pt}}".join([ALG_COL] * COLS)
    out = ["\\begin{longtable}{@{}%s@{}}\\LTcap" % spec]
    wide = any(len(r) > 4 and len(r[4]) > 4 for r in rows)
    gap = "\\newline\n" if wide else "\\hfill "
    for i in range(0, len(rows), COLS):
        cells = []
        for j in range(i, i + COLS):
            if j >= len(rows):
                cells.append("&")
                continue
            pic, alg, n = rows[j][:3]
            num = numbers[j] if numbers else j + 1
            name = f"{prefix}{num}"
            if len(rows[j]) > 4:
                name = rows[j][4]
            if RECORD is not None:
                RECORD.append((prefix, name, n, rows[j][3]))
            cells.append(
                "%s &\n\\textbf{%s}%s%d move%s\\newline\n"
                "\\small %s"
                % (pic, name, gap, n, "s" * (n != 1), alg)
            )
        out.append(" &\n".join(cells) + " \\\\ \\addlinespace[7pt]")
    out.append("\\end{longtable}")
    return "\n".join(out) + "\n"


def cmll_solved(case):
    return roux.corners_key(case) in roux.SOLVED_CORNERS


def case_costs(st, inputs=None):
    """Sub-states the step meets, and their costs, as arrays."""
    if inputs is None:
        costs = st.costs()
        idx = np.array(sorted(costs))
        return idx, np.array([costs[i] for i in idx])
    idx = np.sort(np.asarray(inputs))
    return idx, st.dist[idx].astype(int)


def goal_pool():
    """Solved and the states a few M2, U and L turns from it."""
    pool, front = [SOLVED], [SOLVED]
    moves = [("M", 2)] + [(f, k) for f in "UL" for k in (1, 2, 3)]
    for _ in range(4):
        front = [apply(s, [m]) for s in front for m in moves]
        pool += front
    return pool


def end_of(st, i, seq):
    for mv in seq:
        if mv in st.moves:
            i = int(st.space.step(i, st.moves.index(mv)))
    return i


def examples(st, idx, cost, keep):
    """One case of each length, built backwards from a goal."""
    goals = {}
    for t in goal_pool():
        try:
            goals.setdefault(st.sub(t), t)
        except ValueError:
            continue
    rows, lengths = [], []
    for k in range(1, int(cost.max()) + 1):
        for i in idx[cost == k][:5000].tolist():
            seq = st.solve_sub(i)
            t = goals.get(end_of(st, i, seq), SOLVED)
            turns = [m for m in seq if m[0] not in "xyz"]
            case = apply(t, inverse(turns))
            if st.sub(case) != i:
                continue
            assert htm(seq) == k
            painted = paint(case, keep)
            pic = "\\cubeflat[scale=.92]{%%\n%s}" % painted
            rows.append((pic, tt(seq), k, (case, painted, seq)))
            lengths.append(k)
            break
    assert lengths == sorted(set(cost[cost > 0].tolist())), st.name
    return rows, lengths


def num(n):
    return f"{n:,}".replace(",", "\\,")


def cross_tables(out):
    """Placements per length, and one example of each length."""
    st = cfop.cross_step()
    idx, cost = case_costs(st)
    hist = np.bincount(cost).tolist()
    lines = [
        "\\begin{tabular}{@{}l%s@{}}" % ("r" * len(hist)),
        "\\toprule",
        "Moves & "
        + " & ".join(str(k) for k in range(len(hist)))
        + " \\\\",
        "\\midrule",
        "Placements & " + " & ".join(num(n) for n in hist) + " \\\\",
        "\\bottomrule",
        "\\end{tabular}",
    ]
    write(out, "cross-hist.tex", "\n".join(lines) + "\n")
    rows, lengths = examples(st, idx, cost, CROSS + CENTRES)
    write(out, "algs-cross.tex", longtable(rows, "X", lengths))


def hist_table(columns):
    """Cases per length: one column per step."""
    hists = [np.bincount(cost).tolist() for _, cost in columns]
    top = max(len(h) for h in hists)
    lines = [
        "\\begin{tabular}{@{}r%s@{}}" % ("r" * len(columns)),
        "\\toprule",
        "Moves & "
        + " & ".join(title for title, _ in columns)
        + " \\\\",
        "\\midrule",
    ]
    for k in range(top):
        cells = [
            num(h[k]) if k < len(h) and h[k] else "" for h in hists
        ]
        lines.append("%d & %s \\\\" % (k, " & ".join(cells)))
    lines.append("\\midrule")
    lines.append(
        "Total & " + " & ".join(num(sum(h)) for h in hists) + " \\\\"
    )
    lines += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(lines) + "\n"


def intuitive_tables(out, name, specs):
    """specs: (step, inputs, pieces shown, letter, column title)."""
    columns = []
    for st, inputs, keep, letter, title in specs:
        idx, cost = case_costs(st, inputs)
        columns.append((title, cost))
        rows, lengths = examples(st, idx, cost, keep + CENTRES)
        write(
            out,
            "algs-%s-%s.tex" % (name, letter.lower()),
            longtable(rows, letter, lengths),
        )
    write(out, "hist-%s.tex" % name, hist_table(columns))


def petrus_tables(out):
    a, b, eo, ru = petrus.steps()[:4]
    block = petrus.BLOCK222 + petrus.BLOCK223
    edges = [e for e in EDGES if e not in block]
    intuitive_tables(
        out,
        "petrus",
        [
            (
                a,
                None,
                petrus.BLOCK222,
                "A",
                "$2{\\times}2{\\times}2$",
            ),
            (b, None, block, "B", "$2{\\times}2{\\times}3$"),
            (eo, None, block + edges, "E", "EO"),
            (ru, None, block + petrus.F2L_RU, "T", "F2L"),
        ],
    )


def roux_tables(out):
    fb, sb = roux.steps("htm")[:2]
    a, b, c = roux.lse_steps("htm")
    after_a = np.intersect1d(a.reach, np.flatnonzero(a.dist == 0))
    after_b = np.intersect1d(b.reach, np.flatnonzero(b.dist == 0))
    everything = CORNERS + EDGES
    intuitive_tables(
        out,
        "roux",
        [
            (fb, None, roux.FB, "L", "First"),
            (sb, None, roux.FB + roux.SB, "R", "Second"),
            (a, a.reach, everything, "M", "4a"),
            (b, after_a, everything, "N", "4b"),
            (c, after_b, everything, "Q", "4c"),
        ],
    )


SEXY = "R U R' U' "
TWIST = "R' D' R D "
BEGINNER = [
    ("first", SEXY, "(R U R' U')"),
    ("first", SEXY * 3, "(R U R' U')$\\times$3"),
    ("first", SEXY * 5, "(R U R' U')$\\times$5"),
    ("two", "U R U' R' U' F' U F", None),
    ("two", "U' L' U L U F U' F'", None),
    ("cross", "F R U R' U' F'", None),
    ("edges", "R U R' U R U2 R' U", None),
    ("all", "U R U' L' U R' U' L", None),
    (
        "all",
        TWIST * 2 + "U' " + TWIST * 4 + "U",
        "(R' D' R D)$\\times$2 U' (R' D' R D)$\\times$4 U",
    ),
]


def beginner_rows():
    first = CROSS + ["DFR", "DFL", "DBL", "DBR"] + CENTRES
    two = CROSS + SLOTS + CENTRES
    keeps = {
        "first": (first, False),
        "two": (two, False),
        "cross": (two, True),
        "edges": (two + LL[4:], False),
        "all": (two + LL, False),
    }
    rows = []
    for kind, alg, shown in BEGINNER:
        toks = parse(alg)
        case = invert(apply(SOLVED, toks))
        keep, white = keeps[kind]
        painted = paint(case, keep, white)
        pic = "\\cubeflat[scale=.92]{%%\n%s}" % painted
        text = "\\texttt{%s}" % shown if shown else tt(toks)
        rows.append((pic, text, htm(toks), (case, painted, toks)))
    return rows


def alg_tables(out):
    write(out, "algs-beginner.tex", longtable(beginner_rows(), "S"))
    cross_tables(out)
    petrus_tables(out)
    roux_tables(out)
    f2l_keep = CROSS + SLOT_PIECES["FR"] + CENTRES
    write(
        out,
        "algs-f2l.tex",
        longtable(case_rows("f2l", f2l_keep), "F"),
    )
    keep = CROSS + SLOTS + CENTRES
    write(
        out,
        "algs-oll.tex",
        longtable(
            case_rows("oll", keep, True, mark=petrus.edges_oriented),
            "O",
        ),
    )
    write(
        out,
        "algs-pll.tex",
        longtable(case_rows("pll", keep + LL), "P"),
    )
    corners = ["UFR", "UFL", "UBL", "UBR"]
    write(
        out,
        "algs-cmll.tex",
        longtable(
            case_rows("cmll", F2B + corners, skip=cmll_solved), "C"
        ),
    )


def table_cases():
    """(letter, number, length, (case, colours, moves)) of every
    entry of the algorithm tables, in their order."""
    global RECORD
    RECORD = []
    alg_tables(None)
    found, RECORD = RECORD, None
    return found


PICTURE = re.compile(
    r"(\\cube(?:flat|iso)(?:\[[^]]*\])?\{)"
    r"([WOGRBYX]{54})"
)


def write(out, name, text):
    if out is None:
        return
    text = PICTURE.sub(r"\1%\n\2", text)
    lines = []
    for line in text.splitlines():
        lines += diagrams.wrap(line, 70)
    with open(os.path.join(out, name), "w") as f:
        f.write("\n".join(lines) + "\n")


def tex_name(name):
    for a, b in (
        ("2x2x2", "$2{\\times}2{\\times}2$"),
        ("2x2x3", "$2{\\times}2{\\times}3$"),
        ("<R,U>", "$\\langle R,U\\rangle$"),
    ):
        name = name.replace(a, b)
    return name


def step_table(rows):
    out = [
        "\\begin{tabular}{@{}lrr@{}}",
        "\\toprule",
        "Step & Worst & Mean \\\\",
        "\\midrule",
    ]
    for name, worst, mean in rows:
        out.append(
            "%s & %d & %.2f \\\\" % (tex_name(name), worst, mean)
        )
    out.append("\\bottomrule")
    out.append("\\end{tabular}")
    return "\n".join(out) + "\n"


def method_rows(steps):
    rows = []
    for st in steps:
        s = st.summary()
        rows.append((s["name"], s["worst"], s["mean"]))
    return rows


def roux_rows(metric):
    st = roux.steps(metric)
    rows = method_rows(st[:3]) + roux.lse_rows(st[3:])
    _, _, worst, mean = roux.summary(metric)
    return rows, worst, mean


def with_total(rows, worst=None, mean=None):
    if worst is None:
        worst = sum(r[1] for r in rows)
        mean = sum(r[2] for r in rows)
    return rows + [("\\textbf{Total}", worst, mean)]


def results(out):
    res = {}
    beginner_rows = with_total(method_rows(beginner.steps()))
    cfop_rows = with_total(method_rows(cfop.steps()))
    petrus_rows = with_total(method_rows(petrus.steps()))
    rh, wh, mh = roux_rows("htm")
    rs, ws, ms = roux_rows("stm")
    roux_h = with_total([r for r in rh if r[0] != "LSE"], wh, mh)
    roux_s = with_total([r for r in rs if r[0] != "LSE"], ws, ms)
    res["Beginner"] = beginner_rows
    res["CFOP"] = cfop_rows
    res["Petrus"] = petrus_rows
    res["Roux (HTM)"] = roux_h
    res["Roux (STM)"] = roux_s
    write(out, "steps-beginner.tex", step_table(beginner_rows))
    write(out, "steps-cfop.tex", step_table(cfop_rows))
    write(out, "steps-petrus.tex", step_table(petrus_rows))
    write(out, "steps-roux.tex", roux_table(roux_h, roux_s))
    macros = []
    for key, name in (
        ("Beginner", "beginner"),
        ("CFOP", "cfop"),
        ("Petrus", "petrus"),
        ("Roux (HTM)", "roux"),
        ("Roux (STM)", "rouxstm"),
    ):
        _, worst, mean = res[key][-1]
        macros.append("\\newcommand{\\%sworst}{%d}" % (name, worst))
        macros.append("\\newcommand{\\%smean}{%.2f}" % (name, mean))
    macros += neutral_macros()
    write(out, "numbers.tex", "\n".join(macros) + "\n")
    return res


NAMES = {
    "cfop": "CFOP",
    "petrus": "Petrus",
    "roux": "Roux (HTM)",
    "rouxstm": "Roux (STM)",
}


def load_neutral():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "neutral.json")) as f:
        return json.load(f)


def neutral_macros():
    data = load_neutral()
    out = ["\\newcommand{\\neutralsamples}{%d}" % data["samples"]]
    for name in NAMES:
        d = data[name]
        out.append(
            "\\newcommand{\\%sbest}{%.1f}" % (name, d["best_mean"])
        )
        out.append("\\newcommand{\\%sbound}{%d}" % (name, d["bound"]))
    return out


def neutral_table(out):
    data = load_neutral()
    lines = [
        "\\begin{tabular}{@{}lrrrrr@{}}",
        "\\toprule",
        (
            "& & \\multicolumn{2}{c}{Shortest first step}"
            " & \\multicolumn{2}{c}{Best} \\\\"
        ),
        "\\cmidrule(lr){3-4}\\cmidrule(l){5-6}",
        "Method & Fixed & Mean & Right & 6 & 24 \\\\",
        "\\midrule",
    ]
    for name, label in NAMES.items():
        d = data[name]
        lines.append(
            "%s & %.2f & %.2f & %.0f\\%% & %.2f & %.2f \\\\"
            % (
                label,
                d["fixed_mean"],
                d["rules"][0],
                100 * d["rule_hit"],
                d["best_mean"],
                d["best24_mean"],
            )
        )
    lines += ["\\bottomrule", "\\end{tabular}"]
    write(out, "neutral.tex", "\n".join(lines) + "\n")
    d = data["cfop"]
    steps = [s.name for s in cfop.steps()]
    lines = [
        "\\begin{tabular}{@{}lrrr@{}}",
        "\\toprule",
        "Step & Fixed & Best & Lookahead \\\\",
        "\\midrule",
    ]
    for i, step in enumerate(steps):
        lines.append(
            "%s & %.2f & %.2f & %.2f \\\\"
            % (
                tex_name(step),
                d["fixed_steps"][i],
                d["best_steps"][i],
                d["rules"][i],
            )
        )
    lines += ["\\bottomrule", "\\end{tabular}"]
    write(out, "neutral-cfop.tex", "\n".join(lines) + "\n")


def roux_table(rh, rs):
    out = [
        "\\begin{tabular}{@{}lrrrr@{}}",
        "\\toprule",
        (
            "& \\multicolumn{2}{c}{HTM} & \\multicolumn{2}{c}{STM}"
            " \\\\"
        ),
        "\\cmidrule(lr){2-3}\\cmidrule(l){4-5}",
        "Step & Worst & Mean & Worst & Mean \\\\",
        "\\midrule",
    ]
    for (name, w1, m1), (_, w2, m2) in zip(rh, rs):
        out.append(
            "%s & %d & %.2f & %d & %.2f \\\\" % (name, w1, m1, w2, m2)
        )
    out += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(out) + "\n"


def certificates(out):
    parts = []
    for cert in certify.all_certificates():
        scramble = solver.scramble(cert["state"])
        assert apply(SOLVED, scramble) == cert["state"]
        metric = cert["metric"].upper()
        parts.append(
            "\\subsection*{%s, %d moves (%s)}"
            % (cert["method"], cert["total"], metric)
        )
        parts.append(
            "\\noindent\\begin{tabular}"
            "{@{}m{4.1cm}@{\\hspace{12pt}}L{12.3cm}@{}}"
        )
        parts.append(
            "\\cubeflat[scale=1.8]{%%\n%s} &" % colors(cert["state"])
        )
        parts.append(
            "Scramble (%d moves):\n{\\small\\texttt{%s}}\\par"
            "\\medskip" % (htm(scramble), fmt(scramble))
        )
        parts.append(
            "\\begin{tabularx}{\\linewidth}"
            "{@{}lr>{\\raggedright\\arraybackslash}X@{}}"
        )
        for name, cost, seq in cert["rows"]:
            parts.append(
                "%s & %d & \\small\\texttt{%s} \\\\"
                % (tex_name(name), cost, fmt(algsets.clean(seq)))
            )
        parts.append("\\end{tabularx}\n\\end{tabular}\n")
    write(out, "certificates.tex", "\n".join(parts))


def oriented(pic, edges):
    """Show the reference sticker of each edge, solved."""
    out = list(pic)
    solved = colors(SOLVED)
    for e in edges:
        out[ref(e)] = solved[ref(e)]
    return "".join(out)


LL_CORNERS = ["UFR", "UFL", "UBL", "UBR"]
LL_EDGES = ["UF", "UL", "UB", "UR"]
TWISTED = "R' D' R D R' D' R D U " + "R' D' R D " * 4 + "U'"


def beginner_goals():
    cross = CROSS + CENTRES
    first = cross + beginner.D_CORNERS
    two = CROSS + SLOTS + CENTRES
    return [
        ("Cross", paint(SOLVED, cross)),
        ("First layer corners", paint(SOLVED, first)),
        ("Middle layer", paint(SOLVED, two)),
        ("White cross", oriented(paint(SOLVED, two), LL_EDGES)),
        ("Last layer edges", paint(SOLVED, two + LL_EDGES)),
        ("Corner positions", colors(apply(SOLVED, parse(TWISTED)))),
        ("Corner twists", colors(SOLVED)),
    ]


def cfop_goals():
    two = CROSS + SLOTS + CENTRES
    return [
        ("Cross", paint(SOLVED, CROSS + CENTRES)),
        ("First two layers", paint(SOLVED, two)),
        ("OLL", paint(SOLVED, two, True)),
        ("PLL", colors(SOLVED)),
    ]


def petrus_goals():
    a = petrus.BLOCK222 + CENTRES
    b = a + petrus.BLOCK223
    rest = [e for e in EDGES if e not in b]
    t = b + petrus.F2L_RU
    return [
        ("$2{\\times}2{\\times}2$ block", paint(SOLVED, a)),
        ("$2{\\times}2{\\times}3$ block", paint(SOLVED, b)),
        ("Edge orientation", oriented(paint(SOLVED, b), rest)),
        ("F2L with R and U", oriented(paint(SOLVED, t), LL_EDGES)),
        ("OCLL", paint(SOLVED, t, True)),
        ("PLL", colors(SOLVED)),
    ]


def roux_goals():
    fb = roux.FB + ["L"]
    sb = fb + roux.SB + ["R"]
    cm = sb + LL_CORNERS
    six = LL_EDGES + ["DF", "DB"]
    return [
        ("First block", paint(SOLVED, fb)),
        ("Second block", paint(SOLVED, sb)),
        ("CMLL", paint(SOLVED, cm)),
        ("4a. Edge orientation", oriented(paint(SOLVED, cm), six)),
        (
            "4b. UL and UR",
            oriented(paint(SOLVED, cm + ["UL", "UR"]), six),
        ),
        ("4c. Last four edges", colors(SOLVED)),
    ]


def goal_box(n, title, pic):
    if not title[0].isdigit():
        title = f"{n}. {title}"
    return (
        "\\begin{minipage}[t]{0.24\\linewidth}\\centering\n"
        f"  \\small\\strut {title}\\\\[2pt]\n"
        f"  \\cubeflat[scale=1.15]{{{pic}}}\n"
        "\\end{minipage}%"
    )


def goal_figure(goals):
    boxes = [goal_box(n, t, p) for n, (t, p) in enumerate(goals, 1)]
    rows = [boxes[k : k + 4] for k in range(0, len(boxes), 4)]
    gap = "\n\\hspace{0.01\\linewidth}%\n"
    return "\n\\par\\medskip\n".join(gap.join(r) for r in rows) + "\n"


def sticker(x, y, c, w=1, h=1):
    return "\\filldraw[fill=cube%s] (%g,%g) rectangle +(%g,%g);" % (
        c,
        x,
        y,
        w,
        h,
    )


def face_grid(col, f, x0, y0):
    out = []
    for k in range(9):
        r, c = divmod(k, 3)
        out.append(sticker(x0 + c, y0 - r - 1, col[9 * f + k]))
    return out


NET = {
    "U": (3, 0),
    "L": (0, -3),
    "F": (3, -3),
    "R": (6, -3),
    "B": (9, -3),
    "D": (3, -6),
}


def net_picture(col):
    out = []
    for f, (x, y) in NET.items():
        out += face_grid(col, FACES.index(f), x, y)
    return out


def skew(x, y, z):
    d = 3 - z
    return (round(x + 0.5 * d, 3), round(y + 0.4 * d, 3))


def quad(pts, c):
    path = " -- ".join("(%g,%g)" % skew(*p) for p in pts)
    return "\\filldraw[fill=cube%s] %s -- cycle;" % (c, path)


def iso_picture(col):
    out = []
    for k in range(9):
        r, c = divmod(k, 3)
        y = 2 - r
        out.append(
            quad(
                [
                    (c, y, 3),
                    (c + 1, y, 3),
                    (c + 1, y + 1, 3),
                    (c, y + 1, 3),
                ],
                col[18 + k],
            )
        )
        out.append(
            quad(
                [
                    (3, y, 3 - c),
                    (3, y, 2 - c),
                    (3, y + 1, 2 - c),
                    (3, y + 1, 3 - c),
                ],
                col[27 + k],
            )
        )
        out.append(
            quad(
                [
                    (c, 3, r),
                    (c + 1, 3, r),
                    (c + 1, 3, r + 1),
                    (c, 3, r + 1),
                ],
                col[k],
            )
        )
    return out


def top_picture(col):
    out = face_grid(col, 0, 0, 0)
    t = 0.35
    for c in range(3):
        out.append(sticker(c, -3 - 0.1 - t, col[18 + c], 1, t))
        out.append(sticker(2 - c, 0.1, col[36 + c], 1, t))
        out.append(sticker(-0.1 - t, -c - 1, col[9 + c], t, 1))
        out.append(sticker(3.1, c - 3, col[27 + c], t, 1))
    return out


def alternatives(col):
    pics = [
        ("net", net_picture(col), 0.3),
        ("perspective", iso_picture(col), 0.55),
        ("top view", top_picture(col), 0.55),
    ]
    out = []
    for name, cmds, scale in pics:
        body = "\n".join("  " + c for c in cmds)
        out.append(
            "\\begin{minipage}[b]{0.32\\linewidth}\\centering\n"
            f"\\begin{{tikzpicture}}[scale={scale},line width=.3pt]\n"
            f"{body}\n\\end{{tikzpicture}}\\\\[2pt]\n"
            f"\\small {name}\n\\end{{minipage}}"
        )
    return "\\hfill\n".join(out) + "\n"


def step_pictures(out):
    for name, goals in (
        ("beginner", beginner_goals()),
        ("cfop", cfop_goals()),
        ("petrus", petrus_goals()),
        ("roux", roux_goals()),
    ):
        write(out, "pics-%s.tex" % name, goal_figure(goals))
    after_r = colors(apply(SOLVED, parse("R")))
    write(out, "pics-alternatives.tex", alternatives(after_r))


def main(paper):
    out = os.path.join(paper, "gen")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(paper, "cubedraw.sty"), "w") as f:
        f.write(diagrams.sty())
    alg_tables(out)
    step_pictures(out)
    res = results(out)
    neutral_table(out)
    certificates(out)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "paper")
