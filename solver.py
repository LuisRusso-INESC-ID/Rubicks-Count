"""Kociemba's two-phase algorithm, used to find short scrambles.

Phase 1 brings the cube into <U, D, R2, L2, F2, B2>: corners and
edges oriented and the middle layer edges in the middle layer.
Phase 2 solves it inside that group.  The search is deterministic.
"""

import math
from functools import cache
from itertools import combinations

import numpy as np

from cube import GEOM, PERM, ROTATIONS, apply
from pieces import CORNERS, EDGES, cubie, ref

FACE_MOVES = [(f, k) for f in "URFDLB" for k in (1, 2, 3)]
PHASE2 = [
    i for i, (f, k) in enumerate(FACE_MOVES) if f in "UD" or k == 2
]
AXIS = {"U": 0, "D": 0, "R": 1, "L": 1, "F": 2, "B": 2}
SLICE = [EDGES.index(e) for e in ("FR", "FL", "BL", "BR")]
UD_EDGES = [i for i in range(12) if i not in SLICE]
COMBOS = list(combinations(range(12), 4))
COMBO_RANK = {c: i for i, c in enumerate(COMBOS)}
SOLVED_SLICE = COMBO_RANK[tuple(SLICE)]


def det(a, b, c):
    return (
        a[0] * (b[1] * c[2] - b[2] * c[1])
        - a[1] * (b[0] * c[2] - b[2] * c[0])
        + a[2] * (b[0] * c[1] - b[1] * c[0])
    )


def piece_slots(name):
    """Sticker slots of a position, reference first, clockwise."""
    pos = cubie(name)
    own = [i for i, (p, _) in enumerate(GEOM) if p == pos]
    first = ref(name)
    rest = [s for s in own if s != first]
    if len(rest) == 2:
        n = [GEOM[s][1] for s in [first] + rest]
        if det(*n) < 0:
            rest.reverse()
    return [first] + rest


C_SLOTS = [piece_slots(n) for n in CORNERS]
E_SLOTS = [piece_slots(n) for n in EDGES]
OWNER = {}
for _i, _s in enumerate(C_SLOTS):
    for _x in _s:
        OWNER[_x] = _i
for _i, _s in enumerate(E_SLOTS):
    for _x in _s:
        OWNER[_x] = _i


def cubies(state):
    """(cp, co, ep, eo): the piece and twist at each position."""
    inv = [0] * 54
    for home, slot in enumerate(state):
        inv[slot] = home
    cp, co, ep, eo = [], [], [], []
    for slots_, table, p_out, o_out in (
        (C_SLOTS, C_SLOTS, cp, co),
        (E_SLOTS, E_SLOTS, ep, eo),
    ):
        for here in slots_:
            piece = OWNER[inv[here[0]]]
            p_out.append(piece)
            o_out.append(
                [inv[s] for s in here].index(table[piece][0])
            )
    return cp, co, ep, eo


MOVE_CUBIES = [cubies(PERM[m]) for m in FACE_MOVES]


def multiply(a, m):
    """State a followed by move m, both as cubies."""
    cp, co, ep, eo = a
    mcp, mco, mep, meo = m
    return (
        [cp[mcp[i]] for i in range(8)],
        [(co[mcp[i]] + mco[i]) % 3 for i in range(8)],
        [ep[mep[i]] for i in range(12)],
        [(eo[mep[i]] + meo[i]) % 2 for i in range(12)],
    )


def perm_rank(p):
    n, r = len(p), 0
    for i in range(n):
        smaller = sum(1 for j in range(i + 1, n) if p[j] < p[i])
        r += smaller * math.factorial(n - 1 - i)
    return r


def perm_unrank(r, n):
    items, out = list(range(n)), []
    for i in range(n):
        f = math.factorial(n - 1 - i)
        out.append(items.pop(r // f))
        r %= f
    return out


def twist(co):
    return sum(co[i] * 3 ** (6 - i) for i in range(7))


def flip(eo):
    return sum(eo[i] * 2 ** (10 - i) for i in range(11))


def slice_pos(ep):
    return COMBO_RANK[tuple(i for i in range(12) if ep[i] in SLICE)]


def coords1(c):
    _, co, ep, eo = c
    return twist(co), flip(eo), slice_pos(ep)


def coords2(c):
    cp, _, ep, _ = c
    ud = [UD_EDGES.index(ep[i]) for i in UD_EDGES]
    sl = [SLICE.index(ep[i]) for i in SLICE]
    return perm_rank(cp), perm_rank(ud), perm_rank(sl)


def twist_table():
    out = []
    for t in range(2187):
        co = [t // 3 ** (6 - i) % 3 for i in range(7)]
        co.append(-sum(co) % 3)
        row = []
        for mcp, mco, _, _ in MOVE_CUBIES:
            row.append(
                twist([(co[mcp[i]] + mco[i]) % 3 for i in range(8)])
            )
        out.append(row)
    return out


def flip_table():
    out = []
    for f in range(2048):
        eo = [f >> (10 - i) & 1 for i in range(11)]
        eo.append(sum(eo) % 2)
        row = []
        for _, _, mep, meo in MOVE_CUBIES:
            row.append(
                flip([(eo[mep[i]] + meo[i]) % 2 for i in range(12)])
            )
        out.append(row)
    return out


def slice_table():
    out = []
    for c in COMBOS:
        mark = [1 if i in c else 0 for i in range(12)]
        row = []
        for _, _, mep, _ in MOVE_CUBIES:
            new = [mark[mep[i]] for i in range(12)]
            row.append(
                COMBO_RANK[tuple(i for i in range(12) if new[i])]
            )
        out.append(row)
    return out


def perm_table(part, positions, moves):
    """Moves of the pieces kept on positions (part 0: corners)."""
    n = len(positions)
    index = {p: k for k, p in enumerate(positions)}
    out = []
    for r in range(math.factorial(n)):
        p = perm_unrank(r, n)
        row = []
        for m in moves:
            mp = MOVE_CUBIES[m][part]
            row.append(
                perm_rank([p[index[mp[q]]] for q in positions])
            )
        out.append(row)
    return out


def prune(t1, t2, start, moves):
    """Distance table over pairs of coordinates, by BFS."""
    a, b = np.array(t1), np.array(t2)
    n2 = b.shape[0]
    dist = np.full(a.shape[0] * n2, 255, dtype=np.uint8)
    dist[start] = 0
    d = 0
    while True:
        front = np.flatnonzero(dist == d)
        if front.size == 0:
            break
        x, y = front // n2, front % n2
        for m in moves:
            new = a[x, m] * n2 + b[y, m]
            sel = dist[new] == 255
            dist[new[sel]] = d + 1
        d += 1
    return bytes(dist)


@cache
def tables():
    tw, fl, sl = twist_table(), flip_table(), slice_table()
    p2 = list(range(len(PHASE2)))
    cperm = perm_table(0, list(range(8)), PHASE2)
    udperm = perm_table(2, UD_EDGES, PHASE2)
    slperm = perm_table(2, SLICE, PHASE2)
    all18 = list(range(18))
    return {
        "tw": tw,
        "fl": fl,
        "sl": sl,
        "cperm": cperm,
        "udperm": udperm,
        "slperm": slperm,
        "p_tw": prune(tw, sl, SOLVED_SLICE, all18),
        "p_fl": prune(fl, sl, SOLVED_SLICE, all18),
        "p_c": prune(cperm, slperm, 0, p2),
        "p_u": prune(udperm, slperm, 0, p2),
    }


def allowed(path, m):
    """No face twice in a row; D, L, B never just before U, R, F."""
    if not path:
        return True
    f, g = FACE_MOVES[path[-1]][0], FACE_MOVES[m][0]
    return f != g and not (AXIS[f] == AXIS[g] and f in "DLB")


def phase2(c, limit, T):
    cp, ud, sp = coords2(c)
    n = len(PHASE2)

    def h(a, b, s):
        return max(T["p_c"][a * 24 + s], T["p_u"][b * 24 + s])

    def dfs(a, b, s, depth, path):
        if a == 0 and b == 0 and s == 0:
            return list(path)
        if h(a, b, s) > depth:
            return None
        for j in range(n):
            m = PHASE2[j]
            if not allowed(path, m):
                continue
            path.append(m)
            r = dfs(
                T["cperm"][a][j],
                T["udperm"][b][j],
                T["slperm"][s][j],
                depth - 1,
                path,
            )
            path.pop()
            if r is not None:
                return r
        return None

    for depth in range(limit + 1):
        r = dfs(cp, ud, sp, depth, [])
        if r is not None:
            return r
    return None


def solve(state, target=21, max_phase1=14):
    """Moves (Singmaster tokens) that solve state, centres home."""
    T = tables()
    start = cubies(state)
    best = None

    def dfs(t, f, s, depth, path):
        nonlocal best
        if depth == 0:
            if t == 0 and f == 0 and s == SOLVED_SLICE:
                if path and path[-1] in PHASE2:
                    return False
                c = start
                for m in path:
                    c = multiply(c, MOVE_CUBIES[m])
                room = (len(best) if best else 31) - len(path) - 1
                tail = phase2(c, min(room, 18), T)
                if tail is not None:
                    best = list(path) + tail
                    return len(best) <= target
            return False
        if (
            max(T["p_tw"][t * 495 + s], T["p_fl"][f * 495 + s])
            > depth
        ):
            return False
        for m in range(18):
            if not allowed(path, m):
                continue
            path.append(m)
            done = dfs(
                T["tw"][t][m],
                T["fl"][f][m],
                T["sl"][s][m],
                depth - 1,
                path,
            )
            path.pop()
            if done:
                return True
        return False

    t, f, s = coords1(start)
    for depth in range(max_phase1 + 1):
        if best is not None and depth >= len(best):
            break
        if dfs(t, f, s, depth, []):
            break
    return [FACE_MOVES[m] for m in best]


def scramble(state):
    """Short moves, then maybe a rotation, giving state."""
    for r in ROTATIONS:
        s = apply(state, r)
        if all(s[ref(c)] == ref(c) for c in "UDLRFB"):
            sol = solve(s)
            moves = [(m, (4 - k) % 4) for m, k in reversed(sol)]
            rot = [(m, (4 - k) % 4) for m, k in reversed(r)]
            assert apply(s, sol) == tuple(range(54))
            return moves + rot
    raise ValueError("centres not a rotation")


def from_cubies(cp, co, ep, eo):
    """The sticker state with these cubies; inverse of cubies."""
    state = [0] * 54
    for slots_, p_list, o_list, n in (
        (C_SLOTS, cp, co, 3),
        (E_SLOTS, ep, eo, 2),
    ):
        for here, piece, o in zip(slots_, p_list, o_list):
            for j in range(n):
                state[slots_[piece][j]] = here[(o + j) % n]
    for i in range(54):
        if i % 9 == 4:
            state[i] = i
    return tuple(state)


def parity(p):
    seen, odd = set(), 0
    for i in range(len(p)):
        if i in seen:
            continue
        j = i
        while j not in seen:
            seen.add(j)
            j = p[j]
            odd ^= 1
        odd ^= 1
    return odd


def random_state(rng):
    """A uniformly random solvable state, centres home."""
    cp, ep = list(range(8)), list(range(12))
    rng.shuffle(cp)
    rng.shuffle(ep)
    if parity(cp) != parity(ep):
        ep[0], ep[1] = ep[1], ep[0]
    co = [rng.randrange(3) for _ in range(7)]
    eo = [rng.randrange(2) for _ in range(11)]
    co.append(-sum(co) % 3)
    eo.append(sum(eo) % 2)
    return from_cubies(cp, co, ep, eo)
