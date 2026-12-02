"""Petrus: 2x2x2, 2x2x3, edge orientation, F2L in <R,U>, OCLL, PLL.

The blocks are built at the back left of the D layer, leaving the
R and U faces free.
"""

import numpy as np

from algsets import invert, oll_bits, table, upow
from cfop import pll_step
from cube import GEOM, PERM, SOLVED, apply, compose
from pieces import EDGES, cubie, ref
from steps import BfsStep, PieceCoord, TableStep

BLOCK222 = ["DBL", "DL", "DB", "BL"]
BLOCK223 = ["DFL", "DF", "FL"]
F2L_RU = ["DFR", "DBR", "FR", "BR", "DR"]
FREE_EDGES = ["UF", "UL", "UB", "UR", "FR", "BR", "DR"]
POS_OF = {cubie(e): i for i, e in enumerate(EDGES)}


def edge_pos(slot):
    return POS_OF[GEOM[slot][0]]


class EOCoord:
    """Bit i is set when the edge at position EDGES[i] is flipped."""

    alphabet = range(4096)

    def value(self, state):
        bits = 0
        for e in EDGES:
            loc = state[ref(e)]
            i = edge_pos(loc)
            if loc != ref(EDGES[i]):
                bits |= 1 << i
        return bits

    def table(self, moves):
        out = np.zeros((len(moves), 4096), dtype=np.int64)
        for m, mv in enumerate(moves):
            p = PERM[mv]
            to, flip = [], []
            for i, e in enumerate(EDGES):
                j = edge_pos(p[ref(e)])
                to.append(j)
                flip.append(int(p[ref(e)] != ref(EDGES[j])))
            for b in range(4096):
                new = 0
                for i in range(12):
                    if (b >> i & 1) ^ flip[i]:
                        new |= 1 << to[i]
                out[m, b] = new
        return out

    def home(self):
        return 0


def block222(metric="htm"):
    coords = [PieceCoord(p) for p in BLOCK222]
    return BfsStep(
        "2x2x2 block",
        coords,
        "U D L R F B",
        [[c.home() for c in coords]],
        metric,
    )


def block223(metric="htm"):
    coords = [PieceCoord(p) for p in BLOCK223]
    st = BfsStep(
        "2x2x3 block",
        coords,
        "R U F",
        [[c.home() for c in coords]],
        metric,
    )
    assert len(st.costs()) == 21 * 18 * 16
    return st


def eo_step(metric="htm"):
    coords = [EOCoord()] + [PieceCoord(p) for p in BLOCK223]
    st = BfsStep(
        "Edge orientation",
        coords,
        "R U F",
        [[c.home() for c in coords]],
        metric,
    )
    rest = [c.home() for c in coords[1:]]
    free = [EDGES.index(e) for e in FREE_EDGES]
    inputs = []
    for mask in range(1 << len(free)):
        if mask.bit_count() % 2:
            continue
        bits = sum(
            1 << free[k] for k in range(len(free)) if mask >> k & 1
        )
        inputs.append(st.space.encode([bits] + rest))
    st.costs(inputs)
    return st


def f2l_ru(metric="htm"):
    coords = [PieceCoord(p) for p in F2L_RU]
    st = BfsStep(
        "F2L in <R,U>",
        coords,
        "R U",
        [[c.home() for c in coords]],
        metric,
    )
    assert len(st.costs()) == 6 * 5 * 9 * 7 * 6 * 5
    return st


def ocll_step(metric="htm"):
    oriented = oll_bits(SOLVED)
    algs = []
    for _, _, toks in table("oll", metric).values():
        case = invert(apply(SOLVED, toks))
        if edges_oriented(case):
            algs.append(toks)
    reps = [SOLVED]
    for toks in algs:
        p = apply(SOLVED, toks)
        for a in range(4):
            reps.append(invert(compose(upow(a), p)))
    return TableStep(
        "OCLL",
        reps,
        oll_bits,
        lambda s: oll_bits(s) == oriented,
        algs,
        False,
        metric,
    )


def edges_oriented(state):
    return all(
        GEOM[state[ref(e)]][1] == (0, 1, 0)
        for e in ["UF", "UL", "UB", "UR"]
    )


def steps(metric="htm"):
    return [
        block222(metric),
        block223(metric),
        eo_step(metric),
        f2l_ru(metric),
        ocll_step(metric),
        pll_step(metric),
    ]


if __name__ == "__main__":
    total = 0
    for st in steps():
        s = st.summary()
        total += s["worst"]
        print(
            s["name"],
            s["worst"],
            round(s["mean"], 3),
            len(st.costs()),
        )
    print("total", total)
