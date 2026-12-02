"""Sticker model of the 3x3x3 cube.

Stickers are numbered 0..53, face by face in the order U L F R B D
(the MIUP order W O G R B Y), each face row by row as drawn in the
usual net.  A state is the list pos, where pos[i] is the slot that
holds the sticker whose home slot is i.
"""

FACES = "ULFRBD"
COLORS = "WOGRBY"

NORMAL = {
    "U": (0, 1, 0),
    "L": (-1, 0, 0),
    "F": (0, 0, 1),
    "R": (1, 0, 0),
    "B": (0, 0, -1),
    "D": (0, -1, 0),
}
ROWDIR = {
    "U": (0, 0, 1),
    "L": (0, -1, 0),
    "F": (0, -1, 0),
    "R": (0, -1, 0),
    "B": (0, -1, 0),
    "D": (0, 0, -1),
}
COLDIR = {
    "U": (1, 0, 0),
    "L": (0, 0, 1),
    "F": (1, 0, 0),
    "R": (0, 0, -1),
    "B": (-1, 0, 0),
    "D": (1, 0, 0),
}


def add(*vs):
    return tuple(sum(c) for c in zip(*vs))


def scale(k, v):
    return tuple(k * c for c in v)


def sticker(face, r, c):
    pos = add(
        NORMAL[face],
        scale(r - 1, ROWDIR[face]),
        scale(c - 1, COLDIR[face]),
    )
    return pos, NORMAL[face]


GEOM = [sticker(f, i // 3, i % 3) for f in FACES for i in range(9)]
INDEX = {g: i for i, g in enumerate(GEOM)}
SOLVED = tuple(range(54))


def rot(v, axis, q):
    x, y, z = v
    for _ in range(q % 4):
        if axis == 0:
            x, y, z = x, -z, y  # noqa: PLW0127
        elif axis == 1:
            x, y, z = z, y, -x  # noqa: PLW0127
        else:
            x, y, z = -y, x, z  # noqa: PLW0127
    return (x, y, z)


def layer_perm(axis, layers, q):
    perm = []
    for pos, nrm in GEOM:
        if pos[axis] in layers:
            pos, nrm = rot(pos, axis, q), rot(nrm, axis, q)
        perm.append(INDEX[(pos, nrm)])
    return tuple(perm)


# name: (axis, layers, quarter turns counterclockwise about +axis)
BASIC = {
    "U": (1, {1}, 3),
    "D": (1, {-1}, 1),
    "R": (0, {1}, 3),
    "L": (0, {-1}, 1),
    "F": (2, {1}, 3),
    "B": (2, {-1}, 1),
    "M": (0, {0}, 1),
    "E": (1, {0}, 1),
    "S": (2, {0}, 3),
    "r": (0, {0, 1}, 3),
    "l": (0, {-1, 0}, 1),
    "u": (1, {0, 1}, 3),
    "d": (1, {-1, 0}, 1),
    "f": (2, {0, 1}, 3),
    "b": (2, {-1, 0}, 1),
    "x": (0, {-1, 0, 1}, 3),
    "y": (1, {-1, 0, 1}, 3),
    "z": (2, {-1, 0, 1}, 3),
}
AMOUNT = {"": 1, "2": 2, "'": 3, "2'": 2}
SUFFIX = {1: "", 2: "2", 3: "'"}


def parse(alg):
    toks = []
    for t in alg.replace("(", " ").replace(")", " ").split():
        toks.append((t[0], AMOUNT[t[1:]]))
    return toks


def fmt(toks):
    return " ".join(m + SUFFIX[k] for m, k in toks)


def move_perm(name, k):
    axis, layers, q = BASIC[name]
    return layer_perm(axis, layers, q * k)


PERM = {(m, k): move_perm(m, k) for m in BASIC for k in (1, 2, 3)}


def apply(state, alg):
    toks = parse(alg) if isinstance(alg, str) else alg
    for t in toks:
        p = PERM[t]
        state = tuple(p[s] for s in state)
    return state


def alg_perm(alg):
    return apply(SOLVED, alg)


def compose(state, perm):
    return tuple(perm[s] for s in state)


def inverse(alg):
    toks = parse(alg) if isinstance(alg, str) else alg
    return [(m, (4 - k) % 4) for m, k in reversed(toks)]


MIRROR = {"R": "L", "L": "R", "r": "l", "l": "r"}


def mirror(alg):
    """Mirror an algorithm through the plane between L and R."""
    toks = parse(alg) if isinstance(alg, str) else alg
    out = []
    for m, k in toks:
        if m in "Mx":
            out.append((m, k))
        else:
            out.append((MIRROR.get(m, m), (4 - k) % 4))
    return out


def colors(state):
    out = [""] * 54
    for home, slot in enumerate(state):
        out[slot] = COLORS[home // 9]
    return "".join(out)


def _rotations():
    seen = {}
    frontier = [()]
    seen[SOLVED] = ()
    while frontier:
        nxt = []
        for seq in frontier:
            for r in "xyz":
                s = apply(SOLVED, list(seq) + [(r, 1)])
                if s not in seen:
                    seen[s] = tuple(list(seq) + [(r, 1)])
                    nxt.append(seen[s])
        frontier = nxt
    return [list(v) for v in seen.values()]


ROTATIONS = _rotations()


U_RING = [3, 6, 7, 8, 5, 2, 1, 0]
D_RING = [3, 0, 1, 2, 5, 8, 7, 6]
MIUP_MOVE = dict(zip("WOGRBY", FACES))


def miup(state):
    """The five-line MIUP 2024 text picture of a state."""
    col = colors(state)
    lines = [" " + " ".join(col[i] for i in U_RING)]
    for r in range(3):
        row = ""
        for f in range(1, 5):
            row += col[9 * f + 3 * r : 9 * f + 3 * r + 3] + "|"
        lines.append(row)
    lines.append(" " + " ".join(col[45 + i] for i in D_RING))
    return "\n".join(lines)


def from_miup(seq):
    """Translate MIUP rotations (e.g. RWrw) to Singmaster tokens."""
    toks = []
    for ch in seq.strip():
        face = MIUP_MOVE[ch.upper()]
        toks.append((face, 1 if ch.isupper() else 3))
    return toks
