"""Roux: first block, second block, CMLL, LSE (4a, 4b, 4c).

The blocks are the 1x2x3 blocks on the L and R faces.  M moves
turn the centres U F D B; the L and R centres never move.
"""

import itertools

import numpy as np

from algsets import LL_CORNER_STICKERS, invert, ll_key, table, upow
from bfs import UNSEEN
from cube import PERM, SOLVED, apply, compose
from pieces import ref, slots
from steps import BfsStep, PieceCoord, TableStep

FB = ["DL", "FL", "BL", "DFL", "DBL"]
SB = ["DR", "FR", "BR", "DFR", "DBR"]
LSE_EDGES = ["UF", "UB", "UL", "UR", "DF", "DB"]
LSE_SLOTS = sorted(s for e in LSE_EDGES for s in slots(e))
U_CORNER_SLOTS = [0, 2, 6, 8]


class FirstBlock(BfsStep):
    """Solved up to a rotation x^k, which is then undone."""

    def __init__(self, metric):
        coords = [PieceCoord(p) for p in FB]
        self.rot_of = {}
        goals = []
        for k in range(4):
            p = apply(SOLVED, [("x", k)]) if k else SOLVED
            g = [c.alphabet.index(p[ref(c.name)]) for c in coords]
            goals.append(g)
        super().__init__(
            "First block", coords, "U D L R F B M", goals, metric
        )
        for k, g in enumerate(goals):
            self.rot_of[self.space.encode(g)] = k

    def solve_sub(self, index):
        toks = super().solve_sub(index)
        end = index
        for mv in toks:
            end = int(self.space.step(end, self.moves.index(mv)))
        k = self.rot_of[end]
        return toks + ([("x", (4 - k) % 4)] if k else [])


def second_block(metric="htm"):
    coords = [PieceCoord(p) for p in SB]
    st = BfsStep(
        "Second block",
        coords,
        "R U M r",
        [[c.home() for c in coords]],
        metric,
    )
    assert len(st.costs()) == 6 * 5 * 9 * 9 * 8 * 7 * 8
    return st


def corners_key(state):
    return ll_key(state, LL_CORNER_STICKERS)


SOLVED_CORNERS = {corners_key(PERM[("U", k)]) for k in (1, 2, 3)}
SOLVED_CORNERS.add(corners_key(SOLVED))


def cmll_step(metric="htm"):
    algs = [v[2] for v in table("cmll", metric).values()]
    reps = [SOLVED]
    for toks in algs:
        p = apply(SOLVED, toks)
        for a in range(4):
            for b in range(4):
                reps.append(
                    invert(compose(compose(upow(a), p), upow(b)))
                )
    st = TableStep(
        "CMLL",
        reps,
        corners_key,
        lambda s: corners_key(s) in SOLVED_CORNERS,
        algs,
        False,
        metric,
    )
    assert len(st.costs()) == 24 * 27
    return st


def u_corner_slot(k):
    """Where the U sticker of UFR is after U^k."""
    return (PERM[("U", k)] if k else SOLVED)[ref("UFR")]


def u_offset(state):
    """k such that the U corners are solved after U^-k."""
    loc = state[ref("UFR")]
    for k in range(4):
        if u_corner_slot(k) == loc:
            return k
    raise ValueError("corners not in the U layer")


def lse_coords():
    coords = [PieceCoord(e, LSE_SLOTS) for e in LSE_EDGES]
    coords.append(PieceCoord("U"))
    coords.append(PieceCoord("UFR", U_CORNER_SLOTS))
    return coords


def lse_goals(coords, edges_home, centres, offsets):
    """All LSE states with the given edges home, the others free.

    Every edge is oriented: its U/D sticker is on the U or D face.
    """
    free = [e for e in LSE_EDGES if e not in edges_home]
    places = [ref(e) for e in free]
    goals = []
    for perm in itertools.permutations(places):
        loc = {e: ref(e) for e in edges_home}
        loc.update(zip(free, perm))
        for c in centres:
            for u in offsets:
                digits = [LSE_SLOTS.index(loc[e]) for e in LSE_EDGES]
                digits.append(c)
                digits.append(U_CORNER_SLOTS.index(u_corner_slot(u)))
                goals.append(digits)
    return goals


def lse_steps(metric="htm"):
    coords = lse_coords()
    spec = "M U"
    a = BfsStep(
        "LSE 4a: orient edges",
        coords,
        spec,
        lse_goals(coords, [], [0, 2], range(4)),
        metric,
    )
    b = BfsStep(
        "LSE 4b: UL and UR",
        coords,
        spec,
        lse_goals(coords, ["UL", "UR"], [0, 2], [0]),
        metric,
    )
    c = BfsStep(
        "LSE 4c: last four edges",
        coords,
        spec,
        lse_goals(coords, LSE_EDGES, [0], [0]),
        metric,
    )
    reach = np.flatnonzero(c.dist != UNSEEN)
    assert len(reach) == 720 * 32 * 16 // 2
    for st in (a, b, c):
        st.reach = reach
    return [a, b, c]


def descend_all(st, idx):
    """Vectorised canonical descent; returns the end indices."""
    idx = idx.copy()
    while True:
        d = st.dist[idx]
        todo = np.flatnonzero(d > 0)
        if todo.size == 0:
            return idx
        cur = idx[todo]
        moved = np.zeros(todo.size, dtype=bool)
        for m, c in enumerate(st.mcost):
            new = st.space.step(cur, m)
            ok = (~moved) & (st.dist[new] == st.dist[cur] - c)
            idx[todo[ok]] = new[ok]
            moved |= ok


def lse_totals(lse):
    """Exact cost of 4a+4b+4c for every reachable LSE state."""
    a, b, c = lse
    idx = a.reach
    total = a.dist[idx].astype(np.int64)
    after_a = descend_all(a, idx)
    total += b.dist[after_a]
    after_b = descend_all(b, after_a)
    total += c.dist[after_b]
    return idx, total


def lse_rows(lse):
    """Worst and mean of 4a, 4b, 4c and of the whole LSE.

    Each sub-step is measured on the states it actually receives
    when the LSE starts from a uniformly random state.
    """
    a, b, c = lse
    idx = a.reach
    rows = []
    total = np.zeros(idx.size, dtype=np.int64)
    for st in (a, b, c):
        d = st.dist[idx].astype(np.int64)
        rows.append((st.name, int(d.max()), float(d.mean())))
        total += d
        idx = descend_all(st, idx)
    rows.append(("LSE", int(total.max()), float(total.mean())))
    return rows


def lse_by_offset(lse):
    """Worst and mean LSE cost for each U offset of the corners."""
    idx, total = lse_totals(lse)
    u = lse[0].space.decode(idx)[-1]
    out = {}
    for k in range(4):
        loc = U_CORNER_SLOTS.index(u_corner_slot(k))
        sel = total[u == loc]
        out[k] = (int(sel.max()), float(sel.mean()))
    return out


def steps(metric="htm"):
    return [
        FirstBlock(metric),
        second_block(metric),
        cmll_step(metric),
    ] + lse_steps(metric)


def summary(metric="htm"):
    st = steps(metric)
    fb, sb, cm = st[:3]
    lse = st[3:]
    by_u = lse_by_offset(lse)
    rows = [fb.summary(), sb.summary(), cm.summary()]
    worst, mean = 0, 0.0
    ends = cmll_end_offsets(cm)
    for key, cost in cm.costs().items():
        u = ends[key]
        worst = max(worst, cost + by_u[u][0])
        mean += (cost + by_u[u][1]) / len(ends)
    for s in rows[:2]:
        worst += s["worst"]
        mean += s["mean"]
    return rows, by_u, worst, mean


def cmll_end_offsets(cm):
    return {
        key: u_offset(apply(cm.reps[key], seq))
        for key, (_, seq) in cm.table.items()
    }


if __name__ == "__main__":
    for metric in ("htm", "stm"):
        rows, by_u, worst, mean = summary(metric)
        print(metric)
        for r in rows:
            print(" ", r["name"], r["worst"], round(r["mean"], 3))
        print("  LSE by corner offset", by_u)
        print("  total worst", worst, "mean", round(mean, 3))
