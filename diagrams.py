"""TikZ macro for the rectangular cube picture of MIUP 2024.

Writes cubedraw.sty, which defines

  \\cubeflat[tikz options]{state}

where state is 54 letters W O G R B Y (or X for grey) in the
sticker order of cube.py: faces U L F R B D, each row by row.  A
scale option multiplies the default size.

The side faces L F R B are drawn as in the usual net.  U and D are
strips: the centre is a long sticker, the other eight stickers lie
in a row next to the side faces they touch.  The corner between B
and L appears at both ends of the row, joined by a band beyond the
centre, so that it reads as one sticker.  The centre, the outer
corners of the band and of the frame are rounded, the centre into
semicircles at both ends.  The centres of the side faces are
circles, to show that centres do not move.  The stickers of a
piece touch, with one outline around the piece: a corner is a
square, an edge a rounded lozenge cut into two triangles that
point at their centres.
"""

import math

from cube import D_RING, U_RING

BAND = 0.5
RADIUS = 0.5
CIRCLE = 0.44
SIDE_RADIUS = 0.15
APEX_RADIUS = 0.12
ARC_STEPS = 8
WIDTH = 12


def rect(x0, y0, x1, y1, r=0):
    """A rectangle; r > 0 rounds its corners with that radius."""
    return [(x0, y0, r), (x1, y0, r), (x1, y1, r), (x0, y1, r)]


def face_x(f):
    return 3 * f


def ring_shapes(order, base, ring, centre, band):
    """Polygons of a U or D face drawn as a strip.

    ring, centre and band are the y coordinates where the row
    meets the side faces, where the row meets the centre, and the
    outer edges of the centre and of the band.
    """
    y_side, y_mid, y_out, y_band = ring, centre[0], centre[1], band
    shapes = {}
    for k, idx in enumerate(order):
        f = k // 2
        if k % 2 == 0:
            x0, x1 = face_x(f) + 1, face_x(f) + 2
        elif f < 3:
            x0, x1 = face_x(f) + 2, face_x(f + 1) + 1
        else:
            shapes[base + idx] = [band_shape(y_side, y_out, y_band)]
            continue
        if k % 2 == 0:
            shapes[base + idx] = [
                half(
                    (x0, y_side), (x1, y_side), ((x0 + x1) / 2, y_mid)
                )
            ]
            continue
        shapes[base + idx] = [rect(x0, y_side, x1, y_mid)]
    shapes[base + 4] = [rect(1, y_mid, WIDTH - 1, y_out, RADIUS)]
    return shapes, (WIDTH / 2, (y_mid + y_out) / 2)


def band_shape(y_side, y_out, y_band):
    """The B-L corner sticker of U or D: both ends of the row and
    the band beyond the centre that joins them."""
    return [
        (0, y_side, 0),
        (1, y_side, 0),
        (1, y_out, RADIUS),
        (WIDTH - 1, y_out, RADIUS),
        (WIDTH - 1, y_side, 0),
        (WIDTH, y_side, 0),
        (WIDTH, y_band, RADIUS),
        (0, y_band, RADIUS),
    ]


def rhombus(a, b, apex):
    """Rounded lozenge with diagonal a b and one apex; the other
    apex is its mirror image in a b."""
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    other = (2 * mx - apex[0], 2 * my - apex[1])
    s, p = SIDE_RADIUS, APEX_RADIUS
    return [(*a, s), (*apex, p), (*b, s), (*other, p)]


def arc_points(prev, v, nxt):
    """Points of the rounded corner at v, from side prev to nxt."""
    x, y, r = v
    a, b = unit(v, prev), unit(v, nxt)
    t, s = fillet(a, b, r)
    cx, cy = x + s * (a[0] + b[0]), y + s * (a[1] + b[1])
    start = math.atan2(y + t * a[1] - cy, x + t * a[0] - cx)
    end = math.atan2(y + t * b[1] - cy, x + t * b[0] - cx)
    delta = (end - start + math.pi) % (2 * math.pi) - math.pi
    out = []
    for k in range(ARC_STEPS + 1):
        u = start + delta * k / ARC_STEPS
        out.append((cx + r * math.cos(u), cy + r * math.sin(u), 0))
    return out


def half(a, b, apex):
    """The half of rhombus(a, b, apex) on the side of apex."""
    pa, pp, pb, po = rhombus(a, b, apex)
    m = ARC_STEPS // 2
    return (
        arc_points(po, pa, pp)[m:]
        + arc_points(pa, pp, pb)
        + arc_points(pp, pb, po)[: m + 1]
    )


# Edge stickers of a side face: the diagonal of the lozenge on the
# outer side of the sticker, and the apex next to the centre.
EDGE_HALVES = {
    1: ((1, 0), (2, 0), (1.5, -1)),
    3: ((0, -1), (0, -2), (1, -1.5)),
    5: ((3, -1), (3, -2), (2, -1.5)),
    7: ((1, -3), (2, -3), (1.5, -2)),
}


def flat_shapes():
    shapes, labels = {}, {}
    for f in range(1, 5):
        x0 = face_x(f - 1)
        for i in range(9):
            r, c = divmod(i, 3)
            shapes[9 * f + i] = [rect(x0 + c, -r - 1, x0 + c + 1, -r)]
        for i, (a, b, tip) in EDGE_HALVES.items():
            shapes[9 * f + i] = [
                half(
                    (x0 + a[0], a[1]),
                    (x0 + b[0], b[1]),
                    (x0 + tip[0], tip[1]),
                )
            ]
        shapes[9 * f + 4] = [("circle", x0 + 1.5, -1.5, CIRCLE)]
        labels["LFRB"[f - 1]] = (x0 + 1.5, -1.5)
    top = 0
    up, labels["U"] = ring_shapes(
        U_RING, 0, top, (top + 1, top + 2), top + 2 + BAND
    )
    low = -3
    down, labels["D"] = ring_shapes(
        D_RING, 45, low, (low - 1, low - 2), low - 2 - BAND
    )
    shapes.update(up)
    shapes.update(down)
    return shapes, labels


def outlines():
    """One outline per piece other than the centres."""
    out = []
    for f in range(4):
        x0 = face_x(f)
        out.append(rhombus((x0 + 1, 0), (x0 + 2, 0), (x0 + 1.5, -1)))
        out.append(
            rhombus((x0 + 1, -3), (x0 + 2, -3), (x0 + 1.5, -2))
        )
        if f:
            out.append(rhombus((x0, -1), (x0, -2), (x0 + 1, -1.5)))
        if f < 3:
            out.append(rect(x0 + 2, -1, x0 + 4, 1))
            out.append(rect(x0 + 2, -4, x0 + 4, -2))
    out.append(half((0, -1), (0, -2), (1, -1.5)))
    out.append(half((WIDTH, -1), (WIDTH, -2), (WIDTH - 1, -1.5)))
    out.append(band_shape(-1, 2, 2 + BAND))
    out.append(band_shape(-2, -5, -5 - BAND))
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


def path(poly):
    if poly[0] == "circle":
        _, x, y, r = poly
        return "(%.3f,%.3f) circle[radius=%g]" % (x, y, r)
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


def flat_arrows():
    """Dashed arrows: the clockwise turn of each face."""
    out = []
    for f in range(4):
        x0 = face_x(f)
        out.append(
            "\\cube@arr{(%.2f,-0.5) -- (%.2f,-0.5)}"
            % (x0 + 0.5, x0 + 2.5)
        )
        out.append(
            "\\cube@arr{(%.2f,-0.5) -- (%.2f,-2.5)}"
            % (x0 + 2.5, x0 + 2.5)
        )
        out.append(
            "\\cube@arr{(%.2f,-2.5) -- (%.2f,-2.5)}"
            % (x0 + 2.5, x0 + 0.5)
        )
    y = 0.5
    out.append(
        "\\cube@arr{(%.2f,%.2f) -- (%.2f,%.2f)}"
        % (WIDTH - 0.5, y, 0.5, y)
    )
    y = -3.5
    out.append(
        "\\cube@arr{(%.2f,%.2f) -- (%.2f,%.2f)}"
        % (0.5, y, WIDTH - 0.5, y)
    )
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
    edge = 2 + BAND
    return rect(0, -3 - edge, WIDTH, edge, RADIUS)


HEADER = r"""%% cubedraw.sty -- generated by diagrams.py, do not edit.
%% \cubeflat[opts]{state}: state is 54 letters in W O G R B Y X,
%% faces U L F R B D, row by row.
\NeedsTeXFormat{LaTeX2e}
\ProvidesPackage{cubedraw}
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
    lines = HEADER.replace("%COLOURS%", colours).splitlines()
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
