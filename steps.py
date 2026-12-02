"""Steps of a method: deterministic solvers over a sub-state.

Every step looks only at its sub-state, a function of the full
state, and answers with a fixed move sequence.  This is what makes
the worst case of a method the sum of the worst cases of its steps
(see certify.py, which builds a scramble that attains it).
"""

import heapq

import numpy as np

from bfs import UNSEEN, Space, descend, move_list, piece_table
from cube import SOLVED, apply, compose, inverse
from pieces import CORNER_SLOTS, EDGE_SLOTS, htm, ref, stm

METRICS = {"htm": htm, "stm": stm}


class PieceCoord:
    def __init__(self, name, alphabet=None):
        self.name = name
        self.alphabet = CORNER_SLOTS if len(name) == 3 else EDGE_SLOTS
        if len(name) == 1:
            self.alphabet = [4, 22, 49, 40]
        if alphabet is not None:
            self.alphabet = alphabet

    def table(self, moves):
        return piece_table(moves, self.alphabet)

    def value(self, state):
        return self.alphabet.index(state[ref(self.name)])

    def home(self):
        return self.alphabet.index(ref(self.name))


class Step:
    """Common interface: sub, solve_sub, costs, worst, mean."""

    def solve(self, state):
        return self.solve_sub(self.sub(state))

    def cost(self, sub):
        return self.costs()[sub]

    def summary(self):
        vals = np.array(list(self.costs().values()))
        return {
            "name": self.name,
            "worst": int(vals.max()),
            "mean": float(vals.mean()),
            "hist": np.bincount(vals).tolist(),
        }

    def worst_sub(self, accept=None):
        best = None
        for s, c in self.costs().items():
            if accept is not None and not accept(s):
                continue
            if best is None or c > best[1]:
                best = (s, c)
        return best[0]


class BfsStep(Step):
    def __init__(
        self, name, coords, spec, goals, metric="htm", cost=None
    ):
        self.name = name
        self.coords = coords
        self.moves = move_list(spec)
        weigh = METRICS[metric]
        self.mcost = [
            cost(m) if cost else weigh([m]) for m in self.moves
        ]
        tables = [c.table(self.moves) for c in coords]
        self.space = Space(tables, self.mcost)
        self.goal_indices = [self.space.encode(g) for g in goals]
        self.dist = self.space.search(self.goal_indices)
        self._costs = None

    def sub(self, state):
        digits = [c.value(state) for c in self.coords]
        return self.space.encode(digits)

    def cost(self, sub):
        return int(self.dist[sub])

    def solve_sub(self, index):
        path = descend(self.space, self.dist, index)
        return [self.moves[m] for m in path]

    def costs(self, inputs=None):
        if self._costs is None:
            idx = np.flatnonzero(self.dist != UNSEEN)
            if inputs is not None:
                idx = np.array(inputs)
            self._costs = dict(
                zip(idx.tolist(), self.dist[idx].tolist())
            )
        return self._costs


class MacroStep(Step):
    """Shortest path over a small graph of macro moves.

    Nodes are sub-states; a macro is (tokens, cost, only) where only
    is None or the single node it may be applied to.
    """

    def __init__(self, name, nodes, macros, goal, pieces):
        self.name = name
        self.pieces = pieces
        self.nodes = nodes
        self.macros = macros
        self.perms = [apply(SOLVED, m[0]) for m in macros]
        self.goal = goal
        self._costs = {n: self.path(n)[0] for n in nodes}

    def sub(self, state):
        return tuple(state[ref(p)] for p in self.pieces)

    def act(self, node, i):
        return tuple(self.perms[i][s] for s in node)

    def path(self, start):
        heap = [(0, 0, start, ())]
        seen = {}
        while heap:
            c, _, node, path = heapq.heappop(heap)
            if node in seen:
                continue
            seen[node] = c
            if node == self.goal:
                return c, path
            for i, (toks, mc, only) in enumerate(self.macros):
                if only is not None and only != node:
                    continue
                new = self.act(node, i)
                if new not in seen:
                    heapq.heappush(
                        heap,
                        (c + mc, len(path) + 1, new, path + (i,)),
                    )
        raise ValueError(f"unreachable {start!r}")

    def solve_sub(self, node):
        _, path = self.path(node)
        out = []
        for i in path:
            out += self.macros[i][0]
        return out

    def costs(self):
        return self._costs


class TableStep(Step):
    """Pre-AUF, one algorithm, optional post-AUF; one table."""

    def __init__(self, name, reps, keyf, done, algs, post, metric):
        self.name = name
        self.keyf = keyf
        weigh = METRICS[metric]
        self.options = []
        for a in range(4):
            pre = [("U", a)] if a else []
            for toks in algs:
                for b in range(4 if post else 1):
                    tail = [("U", b)] if b else []
                    seq = pre + toks + tail
                    self.options.append(
                        (weigh(seq), seq, apply(SOLVED, seq))
                    )
        self.options.append((0, [], SOLVED))
        for b in range(1, 4 if post else 1):
            seq = [("U", b)]
            self.options.append((weigh(seq), seq, apply(SOLVED, seq)))
        self.options.sort(key=lambda o: o[0])
        self.done = done
        self.table = {}
        self.reps = {}
        for rep in reps:
            key = keyf(rep)
            if key not in self.table:
                self.table[key] = self.best(rep)
                self.reps[key] = rep

    def best(self, rep):
        for c, seq, perm in self.options:
            if self.done(compose(rep, perm)):
                return c, seq
        raise ValueError("no algorithm for case")

    def sub(self, state):
        return self.keyf(state)

    def solve_sub(self, key):
        return self.table[key][1]

    def costs(self):
        return {k: v[0] for k, v in self.table.items()}


def conj(rot, toks):
    """Conjugate a sequence by a cube rotation (no net rotation)."""
    if not rot:
        return list(toks)
    return list(rot) + list(toks) + inverse(rot)
