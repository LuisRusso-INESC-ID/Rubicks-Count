"""Check candidate algorithms and pick one per case."""

from functools import lru_cache

from algs import CMLL, F2L, NAMES, OLL, PLL, pool
from cube import (
    PERM,
    ROTATIONS,
    SOLVED,
    apply,
    colors,
    compose,
    fmt,
    inverse,
    mirror,
    parse,
)
from pieces import derotate, htm, ref, slots, stm

LL_CORNERS = ["UFR", "UFL", "UBL", "UBR"]
LL_EDGES = ["UF", "UL", "UB", "UR"]
CENTERS = ["U", "D", "F", "B", "L", "R"]
SLOT_PIECES = {
    "FR": ["DFR", "FR"],
    "FL": ["DFL", "FL"],
    "BL": ["DBL", "BL"],
    "BR": ["DBR", "BR"],
}
CROSS = ["DF", "DL", "DB", "DR"]
SLOTS = [p for pair in SLOT_PIECES.values() for p in pair]
F2L_PIECES = CROSS + SLOTS + CENTERS
F2B = [
    "DL",
    "FL",
    "BL",
    "DFL",
    "DBL",
    "DR",
    "FR",
    "BR",
    "DFR",
    "DBR",
    "L",
    "R",
]

LL_STICKERS = sorted(
    {s for p in LL_CORNERS + LL_EDGES for s in slots(p)}
)
LL_CORNER_STICKERS = sorted({s for p in LL_CORNERS for s in slots(p)})


def invert(p):
    q = [0] * len(p)
    for i, j in enumerate(p):
        q[j] = i
    return tuple(q)


def keeps(state, names):
    return all(state[i] == i for n in names for i in slots(n))


def normal_perm(alg, keep):
    """The permutation of alg, rotated so that keep stays home."""
    s = apply(SOLVED, alg)
    for r in ROTATIONS:
        t = apply(s, r)
        if keeps(t, keep):
            return t
    return None


def net_rotation(toks, p):
    """Rotation to append so that toks has the permutation p."""
    s = apply(SOLVED, toks)
    for r in ROTATIONS:
        if apply(s, r) == p:
            return list(r)
    raise ValueError("no rotation")


def clean(toks, p=None):
    """Same permutation as toks, with rotations only at the end."""
    if p is None:
        p = apply(SOLVED, toks)
    toks = derotate(toks + net_rotation(toks, p))[0]
    return merge(toks + net_rotation(toks, p))


def merge(toks):
    """Join neighbouring tokens that turn the same layers."""
    out = []
    for m, k in toks:
        if out and out[-1][0] == m:
            k = (out.pop()[1] + k) % 4
            if not k:
                continue
        out.append((m, k))
    return out


def upow(a):
    return PERM[("U", a)] if a else SOLVED


def ll_key(state, stickers):
    col = colors(state)
    return "".join(col[i] for i in stickers)


def variants(alg, f2l=False):
    toks = parse(alg)
    out = [toks, inverse(toks)]
    m = mirror(toks)
    if f2l:
        m = [("y", 1)] + m + [("y", 3)]
    out += [m, inverse(m)]
    return out


def classify(text, keep, key_of, f2l=False, metric=htm):
    """Map case key -> (length, rank, alg tokens)."""
    best = {}
    for rank, alg in enumerate(pool(text)):
        for v, toks in enumerate(variants(alg, f2l)):
            p = normal_perm(toks, keep)
            if p is None:
                if v == 0:
                    print("rejected:", alg)
                continue
            key = key_of(p)
            if key is None:
                continue
            toks = clean(toks, p)
            if f2l:
                toks = trim_u(toks)
                p = normal_perm(toks, keep)
                if p is None or key_of(p) != key:
                    continue
            cand = (metric(toks), 4 * rank + v, toks)
            if key not in best or cand[:2] < best[key][:2]:
                best[key] = cand
    return best


def trim_u(toks):
    """Drop turns of U at both ends: the pair step adds its own
    U turns, and after the pair is in its slot they are wasted."""
    lo, hi = 0, len(toks)
    while lo < hi and toks[lo][0] == "U":
        lo += 1
    while hi > lo and toks[hi - 1][0] == "U":
        hi -= 1
    return toks[lo:hi]


def pre_post_key(p, stickers, post=True):
    keys = []
    for a in range(4):
        for b in range(4 if post else 1):
            q = compose(compose(upow(a), p), upow(b))
            keys.append(ll_key(invert(q), stickers))
    return min(keys)


def f2l_key(p):
    case = invert(p)
    corner, edge = case[ref("DFR")], case[ref("FR")]
    return min((compose((corner, edge), upow(a))) for a in range(4))


def oll_bits(state):
    col = colors(state)
    return "".join("1" if col[i] == "W" else "0" for i in LL_STICKERS)


def oll_key(p):
    keys = [oll_bits(invert(compose(upow(a), p))) for a in range(4)]
    return min(keys)


def pll_key(p):
    if oll_bits(invert(p)) != oll_bits(SOLVED):
        return None
    return pre_post_key(p, LL_STICKERS)


def cmll_key(p):
    return pre_post_key(p, LL_CORNER_STICKERS)


F2L_KEEP = (
    CROSS
    + SLOT_PIECES["FL"]
    + SLOT_PIECES["BL"]
    + SLOT_PIECES["BR"]
    + CENTERS
)
KINDS = {
    "f2l": (F2L, F2L_KEEP, f2l_key),
    "oll": (OLL, F2L_PIECES, oll_key),
    "pll": (PLL, F2L_PIECES, pll_key),
    "cmll": (CMLL + OLL + PLL, F2B, cmll_key),
}


@lru_cache(None)
def table(kind, metric="htm"):
    m = htm if metric == "htm" else stm
    text, keep, key_of = KINDS[kind]
    return classify(text, keep, key_of, kind == "f2l", m)


@lru_cache(None)
def names(kind):
    """Map case key -> standard name, in the standard order."""
    _, keep, key_of = KINDS[kind]
    out = {}
    for line in NAMES[kind].strip().splitlines():
        name, alg = line.split(": ")
        out[key_of(normal_perm(parse(alg), keep))] = name
    return out


def summary():
    for kind in ["f2l", "oll", "pll", "cmll"]:
        t = table(kind)
        print(
            kind,
            len(t),
            "cases, max length",
            max(v[0] for v in t.values()),
        )


if __name__ == "__main__":
    summary()
    for k, v in sorted(table("pll").items(), key=lambda kv: kv[1][1]):
        print(v[0], fmt(v[2]))
