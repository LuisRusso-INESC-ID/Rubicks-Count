"""The beginner's method, layer by layer.

Each step uses only turns of U and the few algorithms of the
method, applied whole in any of the four directions around the
cube; the step takes the cheapest such sequence, found by
Dijkstra's algorithm over the positions of the pieces it tracks,
and moves are counted as executed, without cancelling.  An
algorithm may be used only if it keeps every piece solved before.
"""

from algsets import CROSS, SLOT_PIECES
from cfop import ORDER, cross_step
from cube import SOLVED, apply, parse
from pieces import CORNERS, ref, slots
from solver import C_SLOTS
from steps import MacroStep, conj

Y = [[], [("y", 1)], [("y", 2)], [("y", 3)]]
U_TURNS = [([("U", k)], 1) for k in (1, 2, 3)]
LL_CORNERS = ["UFR", "UFL", "UBL", "UBR"]
LL_EDGES = ["UF", "UL", "UB", "UR"]
D_CORNERS = [SLOT_PIECES[s][0] for s in ORDER]
MIDDLE = [SLOT_PIECES[s][1] for s in ORDER]

SEXY = "R U R' U'"
RIGHT = "U R U' R' U' F' U F"
LEFT = "U' L' U L U F U' F'"
FLIP = "F R U R' U' F'"
SWAP = "R U R' U R U2 R' U"
CYCLE = "U R U' L' U R' U' L"
TWIST = "R' D' R D R' D' R D"

CUBIE = {s: min(slots(n)) for n in CORNERS for s in slots(n)}


def keeps(toks, pieces):
    p = apply(SOLVED, toks)
    return all(p[s] == s for n in pieces for s in slots(n))


def around(algs, solved):
    """The algorithms in the four directions that keep solved."""
    out = []
    for alg in algs:
        base = parse(alg)
        for rot in Y:
            toks = conj(rot, base)
            if keeps(toks, solved):
                out.append((toks, len(base)))
    return out


class Step(MacroStep):
    """A MacroStep whose nodes may be normalised: sorted (a set of
    stickers) or reduced to the positions of the pieces."""

    def __init__(self, name, pieces, macros, inputs, form=None):
        self.form = form
        self.pieces = pieces
        goal = self.sub(SOLVED)
        macros = [(t, c, None) for t, c in macros]
        self.perms = [apply(SOLVED, m[0]) for m in macros]
        nodes = [n for n in self.orbit(goal, macros) if inputs(n)]
        super().__init__(name, nodes, macros, goal, pieces)

    def norm(self, node):
        if self.form == "set":
            return tuple(sorted(node))
        if self.form == "place":
            return tuple(CUBIE[s] for s in node)
        return node

    def sub(self, state):
        return self.norm(tuple(state[ref(p)] for p in self.pieces))

    def act(self, node, i):
        return self.norm(tuple(self.perms[i][s] for s in node))

    def orbit(self, goal, macros):
        seen, todo = {goal}, [goal]
        while todo:
            node = todo.pop()
            for i in range(len(macros)):
                new = self.act(node, i)
                if new not in seen:
                    seen.add(new)
                    todo.append(new)
        return sorted(seen)


def anywhere(node):
    return True


def corner_step(i):
    solved = CROSS + D_CORNERS[:i]
    macros = U_TURNS + around([SEXY], solved)
    name = f"Corner {i + 1} ({D_CORNERS[i]})"
    return Step(name, [D_CORNERS[i]], macros, anywhere)


def edge_step(i):
    solved = CROSS + D_CORNERS + MIDDLE[:i]
    macros = U_TURNS + around([RIGHT, LEFT], solved)
    name = f"Edge {i + 1} ({MIDDLE[i]})"
    return Step(name, [MIDDLE[i]], macros, anywhere)


F2L = CROSS + D_CORNERS + MIDDLE


def flip_step():
    macros = U_TURNS + around([FLIP], F2L)
    return Step("White cross", LL_EDGES, macros, anywhere, "set")


def swap_step():
    macros = U_TURNS + around([SWAP], F2L)
    return Step("Last layer edges", LL_EDGES, macros, anywhere)


def cycle_step():
    macros = around([CYCLE], F2L + LL_EDGES)
    return Step(
        "Corner positions", LL_CORNERS, macros, anywhere, "place"
    )


def twisted(node):
    """Corners in their positions, twists adding up to 0 mod 3."""
    total = 0
    for name, s in zip(LL_CORNERS, node):
        own = C_SLOTS[CORNERS.index(name)]
        if s not in own:
            return False
        total += own.index(s)
    return total % 3 == 0


def twist_step():
    macros = U_TURNS + [(parse(TWIST), 8)]
    return Step("Corner twists", LL_CORNERS, macros, twisted)


def steps(metric="htm"):
    out = [cross_step(metric)]
    out += [corner_step(i) for i in range(4)]
    out += [edge_step(i) for i in range(4)]
    out += [flip_step(), swap_step(), cycle_step(), twist_step()]
    return out


if __name__ == "__main__":
    total, mean = 0, 0
    for st in steps():
        s = st.summary()
        total += s["worst"]
        mean += s["mean"]
        print(
            f"{s['name']:<22} {s['worst']:3d} {s['mean']:7.3f}"
            f" {len(st.costs())}"
        )
    print("total", total, round(mean, 3))
