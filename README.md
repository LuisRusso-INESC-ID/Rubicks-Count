# Rubik's Count

Exact worst case and average number of moves of four human
methods for the Rubik's Cube: the beginner's method, CFOP, Petrus
and Roux.

Try the cube online, with every case of the paper's algorithm
tables and the worst case certificates:
<https://luisrusso-inesc-id.github.io/Rubicks-Count/web/>

| Method | Worst (HTM) | Mean (HTM) | Worst (STM) | Mean (STM) |
|--------|------------:|-----------:|------------:|-----------:|
| Beginner's | 246     | 150.52     |             |            |
| CFOP   | 87          | 61.03      |             |            |
| Petrus | 73          | 50.80      |             |            |
| Roux   | 78          | 51.22      | 65          | 42.67      |

Each method is a fixed sequence of deterministic steps.  Intuitive
steps (cross, blocks, last six edges) are solved optimally with
the moves the method allows; the others use one algorithm from a
table (41 F2L, 57 OLL, 21 PLL, 42 CMLL cases), and every algorithm
is checked on the model.  For each method the program also builds
a scramble that needs exactly the worst case, and a short
(21 move) way to reach it with Kociemba's two-phase algorithm.

## Files

- `cube.py`: sticker model, moves, MIUP 2024 text pictures
- `pieces.py`: pieces, rotations removal, HTM and STM counts
- `bfs.py`: breadth first search over small coordinates
- `algs.py`: candidate algorithms; `algsets.py` checks them
  and keeps the shortest one per case
- `steps.py`: the three kinds of steps
- `beginner.py`, `cfop.py`, `petrus.py`, `roux.py`: the methods
- `certify.py`: worst case states
- `solver.py`: two-phase solver, for short scrambles
- `neutral.py`: best of six colours, sampled; writes
  `neutral.json` (`make neutral`, about 11 minutes)
- `diagrams.py`: the TikZ package `cubedraw.sty` (the
  rectangular picture)
- `cubedraw/`: that package as it goes to CTAN, with its
  documentation; `make ctan` rebuilds it and writes
  `cubedraw.zip`
- `report.py`: writes the generated parts of the paper
- `web.py`: writes `web/index.html` from `web_template.html`, the
  cube picture as a page: press a centre to turn its face

## Usage

Needs Python 3 and NumPy.

    make test                 # unit tests, about 40 s
    make paper PAPER=../paper # cubedraw.sty and gen/*.tex
    make neutral              # neutral.json, about 11 minutes
    make web                  # web/index.html, the playable cube
    make ctan                 # cubedraw.zip, for CTAN

`python3 beginner.py`, `cfop.py`, `petrus.py` and `roux.py` print
the counts of each step; `python3 certify.py` prints the
certificates.
