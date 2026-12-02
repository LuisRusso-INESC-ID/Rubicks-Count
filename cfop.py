"""CFOP: cross, four F2L pairs, OLL, PLL."""

from algsets import (
    CROSS,
    LL_STICKERS,
    SLOT_PIECES,
    invert,
    ll_key,
    oll_bits,
    table,
    upow,
)
from cube import PERM, SOLVED, apply, compose
from pieces import ref, slots
from steps import (
    METRICS,
    BfsStep,
    MacroStep,
    PieceCoord,
    TableStep,
    conj,
)

ORDER = ["FR", "FL", "BL", "BR"]
TO_FR = {
    "FR": [],
    "FL": [("y", 3)],
    "BL": [("y", 2)],
    "BR": [("y", 1)],
}
TRIGGER = {
    "FR": ("R", 1),
    "FL": ("L", 3),
    "BL": ("L", 1),
    "BR": ("R", 3),
}
U_LAYER_CORNERS = ["UFR", "UFL", "UBL", "UBR"]
U_LAYER_EDGES = ["UF", "UL", "UB", "UR"]
# slot names seen after the rotation that brings a slot to FR
RENAME = {
    "FR": {"FR": "FR", "FL": "FL", "BL": "BL", "BR": "BR"},
    "FL": {"FL": "FR", "BL": "FL", "BR": "BL", "FR": "BR"},
    "BL": {"BL": "FR", "BR": "FL", "FR": "BL", "FL": "BR"},
    "BR": {"BR": "FR", "FR": "FL", "FL": "BL", "BL": "BR"},
}


def cross_step(metric="htm"):
    coords = [PieceCoord(e) for e in CROSS]
    goal = [c.home() for c in coords]
    return BfsStep("Cross", coords, "U D L R F B", [goal], metric)


def trigger(slot, k):
    face, d = TRIGGER[slot]
    return [(face, d), ("U", k), (face, (4 - d) % 4)]


def pair_step(target, solved, metric="htm"):
    rot = TO_FR[target]
    free = [s for s in ORDER if s not in solved]
    macros = [(conj(rot, [("U", k)]), 1, None) for k in (1, 2, 3)]
    for s in free:
        local = RENAME[target][s]
        for k in (1, 2, 3):
            macros.append((conj(rot, trigger(local, k)), 3, None))
    corner, edge = SLOT_PIECES[target]
    back = apply(SOLVED, rot)
    unrot = invert(back)
    seen = [back[ref(corner)], back[ref(edge)]]
    for _, _, toks in table("f2l", metric).values():
        case = invert(apply(SOLVED, toks))
        node = tuple(unrot[case[s]] for s in seen)
        macros.append((conj(rot, toks), METRICS[metric](toks), node))
    cpos = U_LAYER_CORNERS + [SLOT_PIECES[s][0] for s in free]
    epos = U_LAYER_EDGES + [SLOT_PIECES[s][1] for s in free]
    nodes = [
        (c, e)
        for p in cpos
        for c in slots(p)
        for q in epos
        for e in slots(q)
    ]
    goal = (ref(corner), ref(edge))
    name = f"Pair {len(solved) + 1} ({target})"
    return MacroStep(name, nodes, macros, goal, pieces=(corner, edge))


def oll_step(metric="htm", algs=None, name="OLL"):
    if algs is None:
        algs = [v[2] for v in table("oll", metric).values()]
    reps = [SOLVED]
    for toks in algs:
        p = apply(SOLVED, toks)
        for a in range(4):
            reps.append(invert(compose(upow(a), p)))
    goal = oll_bits(SOLVED)
    return TableStep(
        name,
        reps,
        oll_bits,
        lambda s: oll_bits(s) == goal,
        algs,
        False,
        metric,
    )


def pll_key(state):
    return ll_key(state, LL_STICKERS)


def pll_step(metric="htm"):
    algs = [v[2] for v in table("pll", metric).values()]
    reps = [PERM[("U", k)] for k in (1, 2, 3)] + [SOLVED]
    for toks in algs:
        p = apply(SOLVED, toks)
        for a in range(4):
            for b in range(4):
                q = compose(compose(upow(a), p), upow(b))
                reps.append(invert(q))
    goal = pll_key(SOLVED)
    return TableStep(
        "PLL",
        reps,
        pll_key,
        lambda s: pll_key(s) == goal,
        algs,
        True,
        metric,
    )


def steps(metric="htm"):
    out = [cross_step(metric)]
    for i, slot in enumerate(ORDER):
        out.append(pair_step(slot, ORDER[:i], metric))
    out += [oll_step(metric), pll_step(metric)]
    return out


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
