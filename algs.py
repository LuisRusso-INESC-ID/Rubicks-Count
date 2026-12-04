"""Candidate algorithms, as commonly published.

Nothing here is trusted: algsets.py applies every algorithm to the
model, checks what it preserves, finds the case it solves and keeps
the shortest one per case.  Earlier entries win ties.

NAMES gives the standard name of each case, with one published
algorithm that identifies it: F2L and OLL numbers and PLL names
as in the Speedsolving.com wiki (F2L 37 is the solved pair), CMLL
names as in SpeedCubeDB.  Cases are listed in that order.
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


NAMES = {
    "f2l": """
F1: U R U' R'
F2: y' U' R' U R
F3: F' U' F
F4: R U R'
F5: U' R U R' U2 R U' R'
F6: d R' U' R U2' R' U R
F7: U' R U2' R' U2 R U' R'
F8: d R' U2 R U2' R' U R
F9: U' R U' R' d R' U' R
F10: U' R U R' U R U R'
F11: U' R U2' R' d R' U' R
F12: R U' R' U R U' R' U2 R U' R'
F13: d R' U R U' R' U' R
F14: U' R U' R' U R U R'
F15: R' D' R U' R' D R U R U' R'
F16: R U' R' U d R' U' R
F17: R U2 R' U' R U R'
F18: y' R' U2 R U R' U' R
F19: U R U2 R' U R U' R'
F20: y' U' R' U2 R U' R' U R
F21: R U' R' U2 R U R'
F22: y' R' U R U2 R' U' R
F23: U2 R2 U2 R' U' R U' R2
F24: R U R' d R' U R U' R' U R
F25: U' R' F R F' R U R'
F26: y' R U R U R U' R' U' R'
F27: R U' R' U R U' R'
F28: R U R' U' F R' F' R
F29: y' R' U' R U R' U' R
F30: R U R' U' R U R'
F31: R U' R' d R' U R
F32: R U R' U' R U R' U' R U R'
F33: U' R U' R' U2' R U' R'
F34: U F' U F U2 F' U F
F35: U' R U R' U F' U' F
F36: U F' U' F U' R U R'
F38: R' F R F' R U' R' U R U' R' U2 R U' R'
F39: R U' R' U' R U R' U2 R U' R'
F40: R U' R' U R U2' R' U R U' R'
F41: r U' r' U2 r U r' R U R'
F42: R U' R' r U' r' U2 r U r'
""",
    "oll": """
O1: R U2' R2' F R F' U2 R' F R F'
O2: U' R U' R2' D' r U r' D R2 U R'
O3: U f R U R' U' f' U' F R U R' U' F'
O4: f R U R' U' f' U F R U R' U' F'
O5: U2 l' U2 L U L' U l
O6: U2 r U2 R' U' R U' r'
O7: r U R' U R U2 r'
O8: l' U' L U' L' U2 l
O9: U' R U R' U' R' F R2 U R' U' F'
O10: U' R U R' U R' F R F' R U2' R'
O11: U' r' R2 U R' U R U2' R' U M'
O12: U' r R2' U' R U' R' U2 R U' r' R
O13: F U R U2' R' U' R U R' F'
O14: R' F R U R' F' R F U' F'
O15: U2 l' U' l L' U' L U l' U l
O16: U2 r U r' R U R' U' r U' r'
O17: R U R' U R' F R F' U2 R' F R F'
O18: R U2 R2 F R F' U2 M' U R U' r'
O19: U S' R U R' S U' R' F R F'
O20: r' R U R U R' U' r R' M' U R U' r'
O21: R U R' U R U' R' U R U2 R'
O22: R U2' R2' U' R2 U' R2' U2' R
O23: R2' D' R U2 R' D R U2 R
O24: r U R' U' r' F R F'
O25: U2 F R' F' r U R U' r'
O26: y' R U2 R' U' R U' R'
O27: R U R' U R U2' R'
O28: r U R' U' r' R U R U' R'
O29: U R U R' U' R U' R' F' U' F R U R'
O30: U2 F U R U2' R' U' R U2 R' U' F'
O31: U2 R' U' F U R U' R' F' R
O32: S R U R' U' R' F R f'
O33: R U R' U' R' F R F'
O34: R U R2' U' R' F R U R U' F'
O35: R U2' R2' F R F' R U2' R'
O36: U2 L' U' L U' L' U L U L F' L' F
O37: U F R' F' R U R U' R'
O38: U2 R U R' U R U' R' U' R' F R F'
O39: L F' L' U' L U F U' L'
O40: R' F R U R' U' F' U R
O41: U2 R U R' U R U2 R' F R U R' U' F'
O42: R' U' R U' R' U2' R F R U R' U' F'
O43: U R' U' F' U F R
O44: U2 F U R U' R' F'
O45: F R U R' U' F'
O46: R' U' R' F R F' U R
O47: U' F R' F' R U2 R U' R' U R U2' R'
O48: F R U R' U' R U R' U' F'
O49: U2 r U' r2' U r2 U r2' U' r
O50: U2 R' F R2 B' R2' F' R2 B R'
O51: F U R U' R' U R U' R' F'
O52: R U R' U R U' B U' B' R'
O53: l' U' L U' L' U L U' L' U2 l
O54: r U R' U R U' R' U R U2' r'
O55: U R' F R U R U' R2' F' R2 U' R' U R U R'
O56: r U r' U R U' R' U R U' R' r U' r'
O57: R U R' U' M' U R U' r'
""",
    "pll": """
Aa: U' x R' U R' D2 R U' R' D2 R2 x'
Ab: U' x R2' D2 R U R' D2 R U' R x'
E: U x' R U' R' D R U R' D' R U R' D R U' R' D' x
F: y L R2 U R U R2 U' R' U' R2 U' R U2 L' U R'
Ga: y R2 U R' U R' U' R U' R2 D U' R' U R D'
Gb: R' U' R U D' R2 U R' U R U' R U' R2 D
Gc: y R2 U' R U' R U R' U R2 D' U R U' R' D
Gd: y2 R U R' U' D R2 U' R U' R' U R' U R2 D'
H: M2' U M2' U2 M2' U M2'
Ja: y2 x R2' F R F' R U2 r' U r U2 x'
Jb: y2 R' U L U' R U2' L' U L U2 L'
Na: r' D r U2 r' D r U2 r' D r U2 r' D r U2 r' D r U2
Nb: r D r' U2 r D r' U2 r D r' U2 r D r' U2 r D r' U2
Ra: y' R U' R' U' R U R D R' U' R D' R' U2 R'
Rb: R' U2 R U2 R' F R U R' U' R' F' R2' U'
T: R U R' U' R' F R2 U' R' U' R U R' F'
Ua: R U R' U R' U' R2 U' R' U R' U R
Ub: U2 M2 U' M U2 M' U' M2
V: y R U' R U R' D R D' R U' D R2 U R2 D' R2
Y: R' U' R U' L R U2 R' U' R U2 L' U R2 U R
Z: U M' U M2' U M2' U M' U2 M2'
""",
    "cmll": """
O Adjacent: R U R' F' R U R' U' R' F R2 U' R'
O Diagonal: F R U' R' U' R U R' F' R U R' U' R' F R F'
H Columns: U R U R' U R U' R' U R U2 R'
H Rows: F R U R' U' R U R' U' R U R' U' F'
H Column: R' F2 D R2 U R2 D' F2 R
H Row: U2 r U' r2 D' r U' r' D r2 U r'
Pi Right Bar: F R U R' U' R U R' U' F'
Pi Down Slash: U F R' F' R U2 R U' R' U R U2 R'
Pi X: R' F2 D R2 U' R2 D' F2 R
Pi Up Slash: R U2 R' U' R U R' U2 R' F R F'
Pi Columns: U' r U' r2 D' r U r' D r2 U r'
Pi Left Bar: U' R' U' R' F R F' R U' R' U2 R
U Up Slash: U2 R2 D R' U2 R D' R' U2 R'
U Down Slash: R2 D' R U2 R' D R U2 R
U Bottom Row: R' U' R U' R' U2 R2 U R' U R U2 R'
U Rows: U' F R2 D R' U R D' R2 U' F'
U X: U2 r U' r' U r' D' r U' r' D r
U Upper Row: U' F R U R' U' F'
T Left Bar: U' R U R' U' R' F R F'
T Right Bar: U L' U' L U L F' L' F
T Rows: R U2 R' U' R U' R2 U2 R U R' U R
T Bottom Row: r' U r U2 R2 F R F' R
T Top Row: r' D' r U r' D r U' r U r'
T Columns: U2 r U' r2 D' r U2 r' D r2 U r'
Sune Left Bar: U R U R' U R U2 R'
Sune X: U L' U2 L U2 r U' r' F
Sune Up Slash: U F R' F' R U2 R U2 R'
Sune Columns: U R U R' U' R' F R F' R U R' U R U2 R'
Sune Right Bar: U' R U R' U R' F R F' R U2 R'
Sune Down Slash: U r U' r' F R' F' R
Anti Sune Right Bar: U R' U' R U' R' U2 R
Anti Sune Columns: U2 R U R2 F' r F R U' r2 F r
Anti Sune Down Slash: U' F' L F L' U2 L' U2 L
Anti Sune X: U' R U2 R' U2 R' F R F'
Anti Sune Up Slash: U' R' F R F' r U r'
Anti Sune Left Bar: U R U2 R' F R' F' R U' R U' R'
L Best: U' F' r U r' U' r' F r
L Good: U2 F R' F' R U R U' R'
L Pure: R U R' U R U' R' U R U' R' U R U2 R'
L Front Commutator: U2 R U2 R D R' U2 R D' R2
L Diagonal: U2 R U2 R2 F R F' R U2 R'
L Back Commutator: U R' U2 R' D' R U2 R' D R2
""",
}
