"""Build a scramble on which a method needs its worst case.

Go backwards from the solved cube: for each step, from last to
first, take a sub-state where the step is worst, find the step's
solution M for it, and undo M.  Every step's solution depends only
on its own sub-state, so solving the result forwards replays the
same solutions and needs the sum of the worst cases.
"""

import numpy as np

import beginner
import cfop
import petrus
import roux
from cube import SOLVED, apply, fmt, inverse


def backwards(steps, picks, s=SOLVED):
    for st, pick in zip(reversed(steps), reversed(picks)):
        seq = st.solve_sub(pick)
        s = apply(s, inverse(seq))
        assert st.sub(s) == pick, st.name
    return s


def simple(name, steps, metric="htm"):
    picks = [st.worst_sub() for st in steps]
    s = backwards(steps, picks)
    return finish(
        name,
        steps,
        s,
        metric,
        sum(st.cost(p) for st, p in zip(steps, picks)),
    )


def finish(name, steps, s, metric, want):
    rows = []
    state = s
    for st in steps:
        sub = st.sub(state)
        seq = st.solve_sub(sub)
        cost = st.cost(sub)
        rows.append((st.name, cost, seq))
        state = apply(state, seq)
    assert state == SOLVED, name
    total = sum(r[1] for r in rows)
    assert total == want, (name, total, want)
    return {
        "method": name,
        "metric": metric,
        "state": s,
        "rows": rows,
        "total": total,
    }


def roux_cert(metric="htm"):
    st = roux.steps(metric)
    fb, sb, cm = st[:3]
    lse = st[3:]
    idx, total = roux.lse_totals(lse)
    u_digit = lse[0].space.decode(idx)[-1]
    ends = roux.cmll_end_offsets(cm)
    best = None
    for key, cost in cm.costs().items():
        loc = roux.U_CORNER_SLOTS.index(roux.u_corner_slot(ends[key]))
        sel = np.flatnonzero(u_digit == loc)
        j = sel[np.argmax(total[sel])]
        cand = (cost + int(total[j]), key, int(idx[j]))
        if best is None or cand[0] > best[0]:
            best = cand
    _, ckey, lidx = best
    s = SOLVED
    a, b, c = lse
    seqs = []
    i = lidx
    for sub in (a, b, c):
        seq = sub.solve_sub(i)
        seqs += seq
        for mv in seq:
            i = int(sub.space.step(i, sub.moves.index(mv)))
    s = apply(s, inverse(seqs))
    assert a.sub(s) == lidx
    s = backwards(
        [fb, sb, cm], [fb.worst_sub(), sb.worst_sub(), ckey], s
    )
    want = fb.summary()["worst"] + sb.summary()["worst"] + best[0]
    return finish("Roux", st, s, metric, want)


def all_certificates():
    return [
        simple("Beginner's method", beginner.steps()),
        simple("CFOP", cfop.steps()),
        simple("Petrus", petrus.steps()),
        roux_cert("htm"),
        roux_cert("stm"),
    ]


if __name__ == "__main__":
    for cert in all_certificates():
        print(cert["method"], cert["metric"], cert["total"])
        for name, cost, seq in cert["rows"]:
            print(f"  {name:<26} {cost:2d}  {fmt(seq)}")
