"""Breadth first search over products of small coordinates.

A coordinate is a table t of shape (moves, size): t[m, a] is the
value of the coordinate after move m when it was a.  A state is the
mixed radix number whose digits are the coordinates.  Moves have
integer costs, so the search is Dial's version of Dijkstra.
"""

import numpy as np

from cube import PERM, parse

UNSEEN = 255
CHUNK = 1 << 22


def move_list(spec):
    """'R U M' -> [('R',1),('R',2),('R',3),('U',1),...]."""
    return [(m, k) for m in spec.split() for k in (1, 2, 3)]


def piece_table(moves, alphabet):
    idx = {s: i for i, s in enumerate(alphabet)}
    return np.array(
        [[idx[PERM[mv][s]] for s in alphabet] for mv in moves],
        dtype=np.int64,
    )


class Space:
    def __init__(self, tables, costs):
        self.tables = tables
        self.costs = list(costs)
        self.sizes = [t.shape[1] for t in tables]
        self.strides = np.cumprod([1] + self.sizes[:-1])
        self.n = int(np.prod(self.sizes))

    def encode(self, digits):
        return int(
            sum(int(d) * int(s) for d, s in zip(digits, self.strides))
        )

    def decode(self, index):
        return [
            index // s % n for s, n in zip(self.strides, self.sizes)
        ]

    def step(self, index, m):
        digs = self.decode(index)
        new = 0
        for t, d, s in zip(self.tables, digs, self.strides):
            new = new + t[m][d] * s
        return new

    def search(self, goals):
        dist = np.full(self.n, UNSEEN, dtype=np.uint8)
        dist[np.asarray(goals, dtype=np.int64)] = 0
        d, top = 0, 0
        while d <= top:
            front = np.flatnonzero(dist == d)
            for lo in range(0, len(front), CHUNK):
                part = front[lo : lo + CHUNK]
                for m, c in enumerate(self.costs):
                    new = self.step(part, m)
                    mask = dist[new] > d + c
                    if mask.any():
                        dist[new[mask]] = d + c
                        top = max(top, d + c)
            d += 1
        return dist


def descend(space, dist, index):
    """Canonical optimal path to a goal: first improving move."""
    path = []
    while dist[index]:
        for m, c in enumerate(space.costs):
            new = int(space.step(index, m))
            if int(dist[new]) == int(dist[index]) - c:
                path.append(m)
                index = new
                break
        else:
            raise ValueError("no improving move")
    return path


def stats(dist):
    ok = dist[dist != UNSEEN]
    hist = np.bincount(ok)
    return {
        "states": int(ok.size),
        "max": int(ok.max()),
        "mean": float(ok.mean()),
        "hist": hist.tolist(),
    }


def alg_moves(alg, moves):
    return [moves.index(t) for t in parse(alg)]
