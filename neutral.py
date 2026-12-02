"""Colour neutrality: the best of the six bottom colours.

A solver who holds the cube with another face down solves the
recoloured state view(s, r).  Sampling uniform random states gives
the mean of each method when the solver picks the best colour, the
mean when a simple rule picks it, and how often the rule is right.
"""

import json
import random
from multiprocessing import Pool

import numpy as np

import cfop
import petrus
import roux
from cube import ROTATIONS, SOLVED, apply, colors, compose, inverse
from solver import random_state

SAMPLES = 10000
SEED = 2026


def view(s, r):
    """The state s seen after the whole cube turns by r."""
    before = apply(SOLVED, inverse(r))
    return compose(compose(before, s), apply(SOLVED, r))


def bottom_rotations():
    """For each colour, the first rotation that puts it down."""
    out = {}
    for r in ROTATIONS:
        out.setdefault(colors(apply(SOLVED, r))[49], r)
    return [out[c] for c in "YWGBRO"]


BOTTOM = bottom_rotations()
METHODS = None


def methods():
    global METHODS
    if METHODS is None:
        METHODS = {
            "cfop": cfop.steps(),
            "petrus": petrus.steps(),
            "roux": roux.steps("htm"),
            "rouxstm": roux.steps("stm"),
        }
    return METHODS


def step_costs(steps, s):
    out = []
    for st in steps:
        sub = st.sub(s)
        out.append(st.cost(sub))
        s = apply(s, st.solve_sub(sub))
    assert s == SOLVED
    return out


def sample(seed):
    """Step costs of every method in all 24 orientations."""
    s = random_state(random.Random(seed))
    return {
        name: [step_costs(steps, view(s, r)) for r in ROTATIONS]
        for name, steps in methods().items()
    }


SIX = [ROTATIONS.index(r) for r in BOTTOM]


def best_colour(steps, s):
    return min(
        sum(step_costs(steps, view(s, ROTATIONS[i]))) for i in SIX
    )


def climb(args):
    """Local search for a state that is bad in every colour."""
    name, seed, iters = args
    from solver import FACE_MOVES

    rng = random.Random(seed)
    steps = methods()[name]
    s = random_state(rng)
    cur = best_colour(steps, s)
    for _ in range(iters):
        t = apply(s, [rng.choice(FACE_MOVES) for _ in range(2)])
        c = best_colour(steps, t)
        if c >= cur:
            s, cur = t, c
    return cur, s


METHOD_NAMES = ["cfop", "petrus", "roux", "rouxstm"]
CLIMBS = 4
CLIMB_SEED = 100
CLIMB_ITERS = 3000


def summarise(x):
    """x: samples by six colours by steps."""
    n = len(x)
    tot = x.sum(2)
    best = tot.argmin(1)
    rows = np.arange(n)
    rules = []
    for j in range(1, x.shape[2] + 1):
        pick = x[:, :, :j].sum(2).argmin(1)
        rules.append(float(tot[rows, pick].mean()))
    first = x[:, :, 0]
    return {
        "fixed_mean": float(tot[:, 0].mean()),
        "best_mean": float(tot[rows, best].mean()),
        "best_se": float(tot[rows, best].std() / np.sqrt(n)),
        "best_max": int(tot[rows, best].max()),
        "rules": rules,
        "rule_hit": float((first[rows, best] == first.min(1)).mean()),
        "fixed_steps": x[:, 0].mean(0).tolist(),
        "best_steps": x[rows, best].mean(0).tolist(),
    }


def main(out="neutral.json"):
    seeds = range(SEED, SEED + SAMPLES)
    with Pool() as pool:
        res = pool.map(sample, seeds, chunksize=50)
        data = {
            k: np.array([r[k] for r in res]) for k in METHOD_NAMES
        }
        summary = {}
        jobs = []
        for name in METHOD_NAMES:
            x = data[name]
            summary[name] = summarise(x[:, SIX])
            summary[name]["best24_mean"] = float(
                x.sum(2).min(1).mean()
            )
            jobs += [
                (name, CLIMB_SEED + i, CLIMB_ITERS)
                for i in range(CLIMBS)
            ]
        found = pool.map(climb, jobs, chunksize=1)
    for name in METHOD_NAMES:
        worst = int(data[name][:, SIX].sum(2).min(1).argmax())
        state = random_state(random.Random(SEED + worst))
        jobs.append((name, None, 0))
        found.append((summary[name]["best_max"], state))
    for (name, _, _), (cost, state) in zip(jobs, found):
        if cost > summary[name].get("bound", -1):
            summary[name]["bound"] = cost
            summary[name]["bound_state"] = list(state)
    summary["samples"] = SAMPLES
    with open(out, "w") as f:
        json.dump(summary, f, indent=1)


if __name__ == "__main__":
    main()
