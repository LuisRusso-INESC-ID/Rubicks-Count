"""TikZ macro for the rectangular cube picture of MIUP 2024.

Writes cubedraw.sty, which defines

  \\cubeflat[tikz options]{state}

where state is 54 letters W O G R B Y (or X for grey) in the
sticker order of cube.py: faces U L F R B D, each row by row.  A
scale option multiplies the default size.

The side faces L F R B are drawn as in the usual net, except that
the last column of B comes first, next to L.  U and D are strips:
the centre is a long sticker, the other eight stickers lie in a
row next to the side faces they touch.  So the stickers of every
piece touch, with one outline around the piece: a corner is a
square, an edge a superellipse cut in two halves.  The centres are
squircles, those of U and D stretched, to show that centres do not
move.
"""

import itertools
import math

from cube import D_RING, U_RING

RADIUS = 0.4
CIRCLE = 0.44
ELLIPSE = 0.94
POWER = 3
WIDTH = 12


def rect(x0, y0, x1, y1, r=0):
    """A rectangle; r > 0 rounds its corners with that radius."""
    return [(x0, y0, r), (x1, y0, r), (x1, y1, r), (x0, y1, r)]


def face_x(f):
    """Left side of side face f; the last column of B wraps to 0."""
    return 3 * f + 1


def wrap_x(x):
    return x - WIDTH if x >= WIDTH else x


# Control point factor of a cubic Bezier curve that follows a
# quarter of the superellipse and meets it at 45 degrees.
K = (8 * 2 ** (-1 / POWER) - 4) / 3


def at(m, p, k=0, q=(0, 0)):
    return (m[0] + p[0] + k * q[0], m[1] + p[1] + k * q[1])


def quarters(m, dirs):
    """Superellipse quarters around m, from m + d to m + d' for each
    pair of consecutive directions d, d' in dirs."""
    return [
        ("C", at(m, p, K, q), at(m, q, K, p), at(m, q))
        for p, q in itertools.pairwise(dirs)
    ]


def scaled(m, p):
    return (ELLIPSE * (p[0] - m[0]), ELLIPSE * (p[1] - m[1]))


def oval(a, b, apex, full=True):
    """Superellipse with axis ends a, b and apex, scaled by ELLIPSE;
    if not full, only the half on the side of apex."""
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    u, v = scaled(m, a), scaled(m, apex)
    nu, nv = (-u[0], -u[1]), (-v[0], -v[1])
    dirs = [u, v, nu, nv, u] if full else [u, v, nu]
    return {"s": at(m, u), "g": quarters(m, dirs)}


def half(a, b, apex):
    return oval(a, b, apex, False)


def squircle(x0, x1, y):
    """Squircle of half size CIRCLE centred at height y, stretched
    so that its two halves are centred at x0 and x1."""
    r = CIRCLE
    right = quarters((x1, y), [(0, -r), (r, 0), (0, r)])
    left = quarters((x0, y), [(0, r), (-r, 0), (0, -r)])
    top = [("L", (x0, y + r))]
    return {"s": (x1, y - r), "g": right + top + left}


# Edge stickers of a side face: the cut of the oval on the outer
# side of the sticker, and the apex next to the centre.
EDGE_HALVES = {
    1: ((1, 0), (2, 0), (1.5, -1)),
    3: ((0, -1), (0, -2), (1, -1.5)),
    5: ((3, -1), (3, -2), (2, -1.5)),
    7: ((1, -3), (2, -3), (1.5, -2)),
}


def ring_shapes(order, base, y_side, y_mid):
    """U or D: a row next to the side faces, between y_side and
    y_mid, and a long centre beyond it."""
    shapes = {}
    lo, hi = min(y_side, y_mid), max(y_side, y_mid)
    for k, idx in enumerate(order):
        x0 = face_x(k // 2) + 1 + k % 2
        if k % 2 == 0:
            shapes[base + idx] = [
                half(
                    (x0, y_side), (x0 + 1, y_side), (x0 + 0.5, y_mid)
                )
            ]
            continue
        x0 = wrap_x(x0)
        shapes[base + idx] = [rect(x0, lo, x0 + 2, hi)]
    y = y_mid + (y_mid - y_side) / 2
    shapes[base + 4] = [squircle(0.5, WIDTH - 0.5, y)]
    return shapes, (WIDTH / 2, y)


def side_shape(x0, i):
    r, c = divmod(i, 3)
    if i == 4:
        return squircle(x0 + 1.5, x0 + 1.5, -1.5)
    if i % 2 == 0:
        x = wrap_x(x0 + c)
        return rect(x, -r - 1, x + 1, -r)
    a, b, tip = EDGE_HALVES[i]
    dx = x0 if x0 + a[0] <= WIDTH else x0 - WIDTH
    return half(
        (dx + a[0], a[1]), (dx + b[0], b[1]), (dx + tip[0], tip[1])
    )


def flat_shapes():
    shapes, labels = {}, {}
    for f in range(1, 5):
        x0 = face_x(f - 1)
        for i in range(9):
            shapes[9 * f + i] = [side_shape(x0, i)]
        labels["LFRB"[f - 1]] = (x0 + 1.5, -1.5)
    up, labels["U"] = ring_shapes(U_RING, 0, 0, 1)
    down, labels["D"] = ring_shapes(D_RING, 45, -3, -4)
    shapes.update(up)
    shapes.update(down)
    return shapes, labels


def outlines():
    """One outline per piece other than the centres."""
    out = []
    for f in range(4):
        x0 = face_x(f)
        out.append(oval((x0 + 1, 0), (x0 + 2, 0), (x0 + 1.5, -1)))
        out.append(oval((x0 + 1, -3), (x0 + 2, -3), (x0 + 1.5, -2)))
        out.append(oval((x0, -1), (x0, -2), (x0 + 1, -1.5)))
        out.append(rect(x0 - 1, -1, x0 + 1, 1))
        out.append(rect(x0 - 1, -4, x0 + 1, -2))
    return out


def unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy)
    return dx / n, dy / n


def fillet(a, b, r):
    """For a corner with unit sides a and b and an arc of radius r:
    the distance t from the corner to where the arc meets each side,
    and the factor s with centre = corner + s * (a + b)."""
    half = math.acos(max(-1, min(1, a[0] * b[0] + a[1] * b[1]))) / 2
    t = r / math.tan(half)
    s = r / math.sin(half) / math.hypot(a[0] + b[0], a[1] + b[1])
    return t, s


def corner(prev, v, nxt):
    """TikZ path through vertex v, rounded with radius v[2]."""
    x, y, r = v
    if not r:
        return "(%.3f,%.3f)" % (x, y)
    a, b = unit(v, prev), unit(v, nxt)
    t, s = fillet(a, b, r)
    cx, cy = x + s * (a[0] + b[0]), y + s * (a[1] + b[1])
    start = math.degrees(
        math.atan2(y + t * a[1] - cy, x + t * a[0] - cx)
    )
    end = math.degrees(
        math.atan2(y + t * b[1] - cy, x + t * b[0] - cx)
    )
    delta = (end - start + 180) % 360 - 180
    return (
        "(%.3f,%.3f) arc[start angle=%g,delta angle=%g,radius=%g]"
        % (
            x + t * a[0],
            y + t * a[1],
            round(start),
            round(delta),
            r,
        )
    )


def xy(p):
    return "(%.3f,%.3f)" % p


def curve(shape):
    out = xy(shape["s"])
    for seg in shape["g"]:
        if seg[0] == "L":
            out += " -- " + xy(seg[1])
        else:
            out += " .. controls %s and %s .. %s" % tuple(
                xy(p) for p in seg[1:]
            )
    return out + " -- cycle"


def path(poly):
    if isinstance(poly, dict):
        return curve(poly)
    n = len(poly)
    parts = [
        corner(poly[i - 1], poly[i], poly[(i + 1) % n])
        for i in range(n)
    ]
    return " -- ".join(parts) + " -- cycle"


def wrap(text, width=68):
    """Break a TeX line at spaces, keeping lines short."""
    out, line = [], ""
    for word in text.split(" "):
        if line and len(line) + 1 + len(word) > width:
            out.append(line)
            line = "  " + word
        else:
            line = word if not line else line + " " + word
    out.append(line)
    return out


def sticker_lines(shapes):
    out = []
    for i in range(54):
        cmd = "ct" if i % 9 == 4 else "st"
        for poly in shapes[i]:
            out += wrap(
                "\\cube@%s{%d}{%s}%%" % (cmd, i + 1, path(poly))
            )
    for poly in outlines():
        out += wrap("\\cube@ol{%s}%%" % path(poly))
    return out


def label_lines(labels):
    return [
        "\\cube@lab{%s}{%d}{(%.3f,%.3f)}%%"
        % (face, 9 * "ULFRBD".index(face) + 5, x, y)
        for face, (x, y) in sorted(labels.items())
    ]


def ring_arrows(xs, y):
    """Arrows at height y from corner to corner, through xs."""
    out = []
    for a, b in itertools.pairwise(xs):
        start = a + (0.4 if b > a else -0.4)
        out.append(
            "\\cube@arr{(%.2f,%.2f) -- (%.2f,%.2f)}"
            % (start, y, b, y)
        )
    return out


def arrow(a, b):
    return "\\cube@arr{(%.2f,%.2f) -- (%.2f,%.2f)}" % (a + b)


def flat_arrows():
    """Dashed arrows: the clockwise turn of each face."""
    out = []
    for f in range(3):
        lo, hi = face_x(f) + 0.5, face_x(f) + 2.5
        out += [
            arrow((lo, -0.5), (hi, -0.5)),
            arrow((hi, -0.5), (hi, -2.5)),
            arrow((hi, -2.5), (lo, -2.5)),
            arrow((lo, -2.5), (lo, -0.5)),
        ]
    lo = face_x(3) + 0.5
    out += [
        arrow((lo, -2.5), (lo, -0.5)),
        arrow((0.5, -0.5), (0.5, -2.5)),
    ]
    corners = [face_x(f) for f in range(4)]
    out += ring_arrows(corners[::-1], 0.5)
    out += ring_arrows(corners, -3.5)
    return out


COLOURS = {
    "W": (255, 255, 255),
    "O": (255, 89, 0),
    "G": (0, 155, 72),
    "R": (185, 0, 0),
    "B": (0, 69, 173),
    "Y": (255, 213, 0),
    "X": (185, 185, 185),
}


def frame():
    """The black ground behind the stickers."""
    return rect(0, -5, WIDTH, 2, RADIUS)


VERSION = "2026/12/03 v1.0"
HEADER = r"""%% cubedraw.sty: pictures of the Rubik's Cube in which
%% every piece is drawn whole.  See cubedraw-doc.pdf.
%%
%% Copyright (c) 2026 Luís M. S. Russo
%% Released under the MIT License; see the file LICENSE.
%%
%% \cubeflat[opts]{state}: state is 54 letters in W O G R B Y X,
%% faces U L F R B D, row by row.  The coordinates below are
%% computed by diagrams.py, in
%% https://github.com/LuisRusso-INESC-ID/Rubicks-Count
\NeedsTeXFormat{LaTeX2e}
\ProvidesPackage{cubedraw}[%VERSION% Rubik's Cube pictures]
\RequirePackage{tikz}
%COLOURS%
\newif\ifcubelabels
\newif\ifcubearrows
\newcount\cube@n
\def\cube@parse#1{\cube@n=0 \cube@parsei#1\relax}
\def\cube@parsei#1{%
  \ifx#1\relax\else
    \advance\cube@n by 1
    \expandafter\def\csname cube@s@\the\cube@n\endcsname{#1}%
    \expandafter\cube@parsei
  \fi}
\def\cube@col#1{cube\csname cube@s@#1\endcsname}
\def\cube@st#1#2{\filldraw[fill=\cube@col{#1},
  draw=\cube@col{#1},line width=.2pt] #2;}
\def\cube@ct#1#2{\filldraw[fill=\cube@col{#1},draw=black,
  line width=.3pt] #2;}
\def\cube@ol#1{\draw[line width=.3pt] #1;}
\def\cube@inkW{black}\def\cube@inkY{black}\def\cube@inkX{black}
\def\cube@inkO{white}\def\cube@inkG{white}
\def\cube@inkR{white}\def\cube@inkB{white}
\def\cube@ink#1{\csname cube@ink\csname cube@s@#1\endcsname
  \endcsname}
\def\cube@lab#1#2#3{\ifcubelabels\node[font=\scriptsize
  \bfseries,text=\cube@ink{#2}] at #3 {#1};\fi}
\def\cube@arr#1{\ifcubearrows
  \draw[black,line width=2pt,dash pattern=on 6pt off 2pt,
    shorten <=-.5pt,shorten >=5pt] #1;
  \draw[white,line width=1pt,dash pattern=on 5pt off 3pt,
    -{Stealth[length=9pt,width=7pt,color=black,fill=white,
    line width=.5pt]}] #1;\fi}
"""


def macro(name, shapes, labels, back, extra=()):
    out = [
        "\\newcommand{\\%s}[2][]{%%" % name,
        "\\cube@parse{#2}%",
        "\\begin{tikzpicture}[scale=.18,#1]%",
    ]
    if back:
        out += wrap("\\fill[black] %s;%%" % path(back))
    out += sticker_lines(shapes) + label_lines(labels) + list(extra)
    out += ["\\end{tikzpicture}}"]
    return out


def sty():
    colours = "\n".join(
        "\\definecolor{cube%s}{RGB}{%d,%d,%d}" % ((c,) + rgb)
        for c, rgb in COLOURS.items()
    )
    header = HEADER.replace("%VERSION%", VERSION)
    lines = header.replace("%COLOURS%", colours).splitlines()
    lines.append("\\usetikzlibrary{arrows.meta}")
    shapes, labels = flat_shapes()
    back = frame()
    lines += macro("cubeflat", shapes, labels, back, flat_arrows())
    lines.append("\\endinput")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    import sys

    out = sys.argv[1] if len(sys.argv) > 1 else "cubedraw.sty"
    with open(out, "w") as f:
        f.write(sty())
