"""Candidate algorithms, as commonly published.

Nothing here is trusted: algsets.py applies every algorithm to the
model, checks what it preserves, finds the case it solves and keeps
the shortest one per case.  Earlier entries win ties.
"""

F2L = """
U R U' R'
y' U' R' U R y
y' R' U' R y
R U R'
U' R U R' U2 R U' R'
y' U R' U' R U2 R' U R y
U' R U2 R' U2 R U' R'
y' U R' U2 R U2 R' U R y
y' U R' U' R U' R' U' R y
U' R U R' U R U R'
U' R U2 R' U y' R' U' R y
R' U2 R2 U R2 U R
y' U R' U R U' R' U' R y
U' R U' R' U R U R'
y' R' U R U2 y R U R'
R U' R' U2 F' U' F
R U2 R' U' R U R'
y' R' U2 R U R' U' R y
U R U2 R' U R U' R'
y' U' R' U2 R U' R' U R y
U2 R U R' U R U' R'
y' U2 R' U' R U' R' U R y
U2 R2 U2 R' U' R U' R2
U F' U F U' F' U' F
U' R' F R F' R U R'
U R U' R' U' F' U F
R U' R' U R U' R'
y' R' U R U' R' U R y
R U' R' U' R U R' U' R U R'
R U R' U' R U R'
R U' R' U y' R' U R y
R U R' U' R U R' U' R U R'
U' R U' R' U2 R U' R'
U R U R' U2 R U R'
U2 R U' R' U' F' U F
U F' U' F U' R U R'
R2 U2 F R2 F' U2 R' U R'
R U' R' U' R U R' U2 R U' R'
R U' R' U R U2 R' U R U' R'
R U2 R U R' U R U2 R2
R U R' U' R U2 R' U' R U R'
F' U F U2 R U R'
R U R' U2 R U' R' U R U' R'
F U R U' R' F' R U' R'
U R U' R' U R U' R' U R U' R'
R U' R' U' R U' R' U R U2 R'
U' F' U F U R U' R'
U F' U F U2 R U R'
R U R' U' F R' F' R
R U F R U R' U' F' R'
R F U R U' R' F' U' R'
R U' R' F R U R' U' F' R U' R'
R U' R' r U' r' U2 r U r'
R2 U2 R' U' R U' R' U2 R'
"""

OLL = """
R U2 R2 F R F' U2 R' F R F'
F R U R' U' F' f R U R' U' f'
f R U R' U' f' U' F R U R' U' F'
f R U R' U' f' U F R U R' U' F'
r' U2 R U R' U r
r U2 R' U' R U' r'
r U R' U R U2 r'
l' U' L U' L' U2 l
R U R' U' R' F R2 U R' U' F'
R U R' U R' F R F' R U2 R'
r U R' U R' F R F' R U2 r'
M' R' U' R U' R' U2 R U' R r'
F U R U' R2 F' R U R U' R'
R' F R U R' F' R F U' F'
r' U' r R' U' R U r' U r
r U r' R U R' U' r U' r'
F R' F' R2 r' U R U' R' U' M'
r U R' U R U2 r2 U' R U' R' U2 r
r' R U R U R' U' M' R' F R F'
r U R' U' M2 U R U' R' U' M'
R U2 R' U' R U R' U' R U' R'
R U2 R2 U' R2 U' R2 U2 R
R2 D' R U2 R' D R U2 R
r U R' U' r' F R F'
F' r U R' U' r' F R
R U2 R' U' R U' R'
R U R' U R U2 R'
r U R' U' r' R U R U' R'
R U R' U' R U' R' F' U' F R U R'
F R' F R2 U' R' U' R U R' F2
R' U' F U R U' R' F' R
L U F' U' L' U L F L'
R U R' U' R' F R F'
R U R2 U' R' F R U R U' F'
R U2 R2 F R F' R U2 R'
L' U' L U' L' U L U L F' L' F
F R' F' R U R U' R'
R U R' U R U' R' U' R' F R F'
L F' L' U' L U F U' L'
R' F R U R' U' F' U R
R U R' U R U2 R' F R U R' U' F'
R' U' R U' R' U2 R F R U R' U' F'
F' U' L' U L F
F U R U' R' F'
F R U R' U' F'
R' U' R' F R F' U R
R' U' R' F R F' R' F R F' U R
F R U R' U' R U R' U' F'
r U' r2 U r2 U r2 U' r
r' U r2 U' r2 U' r2 U r'
F U R U' R' U R U' R' F'
R U R' U R U' B U' B' R'
r' U' R U' R' U R U' R' U2 r
r U R' U R U' R' U R U2 r'
R' F R U R U' R2 F' R2 U' R' U R U R'
R U2 R2 U' R U' R' U2 F R F'
r' U' r U' R' U R U' R' U R r' U r
R U R' U' M' U R U' r'
"""

PLL = """
x R' U R' D2 R U' R' D2 R2 x'
x R2 D2 R U R' D2 R U' R x'
x' R U' R' D R U R' D' R U R' D R U' R' D' x
R' U' F' R U R' U' R' F R2 U' R' U' R U R' U R
R2 U R' U R' U' R U' R2 U' D R' U R D'
R' U' R U D' R2 U R' U R U' R U' R2 D
R2 U' R U' R U R' U R2 U D' R U' R' D
R U R' U' D R2 U' R U' R' U R' U R2 D'
M2 U M2 U2 M2 U M2
R2 U2 R U2 R2 U2 R2 U2 R U2 R2
R' U L' U2 R U' R' U2 R L
R U R' F' R U R' U' R' F R2 U' R'
R U R' U R U R' F' R U R' U' R' F R2 U' R' U2 R U' R'
R' U R U' R' F' U' F R U R' F R' F' R U' R
R U' R' U' R U R D R' U' R D' R' U2 R'
R2 F R U R U' R' F' R U2 R' U2 R
R U R' U' R' F R2 U' R' U' R U R' F'
R U' R U R U R U' R' U' R2
R2 U R U R' U' R' U' R' U R'
M2 U M U2 M' U M2
M2 U' M U2 M' U' M2
R' U R' U' y R' F' R2 U' R' U R' F R F
F R U' R' U' R U R' F' R U R' U' R' F R F'
M' U M2 U M2 U M' U2 M2
M2 U M2 U M' U2 M2 U2 M'
R' U' R U' R U R U' R' U R U R2 U' R'
L U' R U2 L' U R' L U' R U2 L' U R'
R' U L' U2 R U' L R' U L' U2 R U' L
z U R' D R2 U' R D' U R' D R2 U' R D' z'
z D' R U' R2 D R' U D' R U' R2 D R' U z'
R U R' U' R' F R2 U' R' U' R U R' F'
"""

CMLL = """
R U R' F' R U R' U' R' F R2 U' R'
r2 D r' U r D' R2 U' F' U' F
F R U' R' U' R U R' F' R U R' U' R' F R F'
R U2 R' U' R U R' U' R U' R'
F R U R' U' R U R' U' R U R' U' F'
R U2 R2 F R F' U2 R' F R F'
r U' r2 D' r U' r' D r2 U r'
F R U R' U' R U R' U' F'
F R' F' R U2 R U' R' U R U2 R'
R' F R U F U' R U R' U' F'
R U2 R' U' R U R' U2 R' F R F'
r U' r2 D' r U r' D r2 U r'
R' U' R' F R F' R U' R' U2 R
R2 D R' U2 R D' R' U2 R'
R2 D' R U2 R' D R U2 R
R2 F U' F U F2 R2 U' R' F R
F R2 D R' U R D' R2 U' F'
r U' r' U r' D' r U' r' D r
F R U R' U' F'
R U R' U' R' F R F'
L' U' L U L F' L' F
F R' F R2 U' R' U' R U R' F2
r' U r U2 R2 F R F' R
r' D' r U r' D r U' r U r'
r2 D' r U r' D r2 U' r' U' r
R U R' U R U2 R'
L' U2 L U2 L F' L' F
F R' F' R U2 R U2 R'
R U R' U R' F R F' R U2 R'
R U' L' U R' U' L
R' U' R U' R' U2 R
R2 D R' U R D' R' U R' U' R U' R'
F' L F L' U2 L' U2 L
R U2 R' U2 R' F R F'
L' U R U' L U R'
R' F R F' R' F R F' R U R' U' R U R'
F R U' R' U' R U R' F'
F R' F' R U R U' R'
R U2 R' U' R U R' U' R U R' U' R U' R'
R U2 R D R' U2 R D' R2
R' U' R U R' F' R U R' U' R' F R2
R' U2 R' D' R U2 R' D R2
"""


def pool(text):
    return [ln.strip() for ln in text.strip().splitlines()]
