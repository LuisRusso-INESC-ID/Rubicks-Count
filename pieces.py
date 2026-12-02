"""Pieces, their reference stickers and move counting."""

from cube import GEOM, INDEX, NORMAL, parse

PRIORITY = "UDFBLR"


def cubie(name):
    """Cubie position of a piece given by its faces, e.g. 'DLB'."""
    pos = (0, 0, 0)
    for f in name:
        pos = tuple(a + b for a, b in zip(pos, NORMAL[f]))
    return pos


def ref(name):
    """Reference sticker: the U/D sticker, else the F/B one."""
    pos = cubie(name)
    for f in PRIORITY:
        if f in name:
            return INDEX[(pos, NORMAL[f])]
    raise ValueError(name)


def slots(name):
    pos = cubie(name)
    return [i for i, (p, _) in enumerate(GEOM) if p == pos]


def kind_slots(nzero):
    return [
        i
        for i, (p, n) in enumerate(GEOM)
        if sum(c == 0 for c in p) == nzero
    ]


CORNER_SLOTS = kind_slots(0)
EDGE_SLOTS = kind_slots(1)
CENTER_SLOTS = kind_slots(2)

CORNERS = ["UFR", "UFL", "UBL", "UBR", "DFR", "DFL", "DBL", "DBR"]
EDGES = [
    "UF",
    "UL",
    "UB",
    "UR",
    "FR",
    "FL",
    "BL",
    "BR",
    "DF",
    "DL",
    "DB",
    "DR",
]


def face_of(slot):
    return "ULFRBD"[slot // 9]


def at_home(state, names):
    return all(state[ref(n)] == ref(n) for n in names)


# Fixed-centre frame of each face after a cube rotation.
ROT_FRAME = {
    "x": {"U": "F", "F": "D", "D": "B", "B": "U"},
    "y": {"F": "R", "R": "B", "B": "L", "L": "F"},
    "z": {"U": "L", "R": "U", "D": "R", "L": "D"},
}
# wide and slice moves as face turns plus a rotation
AS_FACES = {
    "r": ([("L", 1)], ("x", 1)),
    "l": ([("R", 1)], ("x", 3)),
    "u": ([("D", 1)], ("y", 1)),
    "d": ([("U", 1)], ("y", 3)),
    "f": ([("B", 1)], ("z", 1)),
    "b": ([("F", 1)], ("z", 3)),
    "M": ([("R", 1), ("L", 3)], ("x", 3)),
    "E": ([("U", 1), ("D", 3)], ("y", 3)),
    "S": ([("F", 3), ("B", 1)], ("z", 1)),
}
OPP = {"U": "D", "D": "U", "L": "R", "R": "L", "F": "B", "B": "F"}


def turn_frame(frame, rot, k):
    for _ in range(k):
        new = dict(frame)
        for dst, src in ROT_FRAME[rot].items():
            new[dst] = frame[src]
        frame = new
    return frame


def face_turns(alg):
    """Rewrite an algorithm with face turns only (fixed centres)."""
    toks = parse(alg) if isinstance(alg, str) else alg
    frame = {f: f for f in "UDLRFB"}
    out = []
    for m, k in toks:
        if m in "xyz":
            frame = turn_frame(frame, m, k)
        elif m in AS_FACES:
            faces, (rot, rk) = AS_FACES[m]
            for f, fk in faces:
                out.append((frame[f], fk * k % 4))
            frame = turn_frame(frame, rot, rk * k % 4)
        else:
            out.append((frame[m], k))
    return simplify(out)


SLICE_OF = {
    "L": ("M", 1),
    "R": ("M", 3),
    "D": ("E", 1),
    "U": ("E", 3),
    "F": ("S", 1),
    "B": ("S", 3),
}
SLICE_FACE = {"M": "L", "E": "D", "S": "F"}


def derotate(alg):
    """Remove rotations by renaming later moves.

    Returns the moves and the net rotation left at the end.
    """
    toks = parse(alg) if isinstance(alg, str) else alg
    frame = {f: f for f in "UDLRFB"}
    out = []
    for m, k in toks:
        if m in "xyz":
            frame = turn_frame(frame, m, k)
        elif m in SLICE_FACE:
            s, d = SLICE_OF[frame[SLICE_FACE[m]]]
            out.append((s, d * k % 4))
        elif m.islower():
            out.append((frame[m.upper()].lower(), k))
        else:
            out.append((frame[m], k))
    return out, frame


def simplify(toks):
    out = []
    for m, k in toks:
        out.append((m, k))
        while True:
            j = len(out) - 2
            if j >= 0 and out[j][0] == OPP[out[-1][0]]:
                j -= 1
            if j < 0 or out[j][0] != out[-1][0] or j == len(out) - 1:
                break
            m2, k2 = out.pop()
            amt = (out[j][1] + k2) % 4
            if amt:
                out[j] = (m2, amt)
            else:
                out.pop(j)
            if not out:
                break
    return out


def htm(alg):
    return len(face_turns(alg))


def stm(alg):
    toks = parse(alg) if isinstance(alg, str) else alg
    out = []
    for m, k in toks:
        if m in "xyz":
            continue
        if out and out[-1][0] == m:
            amt = (out[-1][1] + k) % 4
            out.pop()
            if amt:
                out.append((m, amt))
        else:
            out.append((m, k))
    return len(out)
