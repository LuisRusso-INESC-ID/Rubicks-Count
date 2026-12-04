"""Write the paper as one LaTeX file, for journal submission.

Inlines every \\input{gen/...} of overleaf/main.tex and expands
\\algtable, so the submission is main.tex, cubedraw.sty and the
PDF, with no subfolders.

Usage: python3 flatten.py PAPER_DIR OUT_DIR, or make submit
"""

import os
import re
import shutil
import sys

INPUT = re.compile(r"\\input\{(gen/[^}]+)\}")


def read(paper, name):
    """The file as \\input reads it: its last line still ends, and
    {} keeps the space of the line after \\input from being
    skipped."""
    with open(os.path.join(paper, name + ".tex")) as f:
        return f.read().rstrip("\n") + "\n{}"


def group(text, i):
    """The braced group starting at text[i] and the index after it."""
    assert text[i] == "{", text[i : i + 20]
    depth = 0
    for j in range(i, len(text)):
        depth += {"{": 1, "}": -1}.get(text[j], 0)
        if depth == 0:
            return text[i + 1 : j], j + 1
    raise ValueError("unbalanced braces")


def skip(text, i):
    while text[i] in " \t\n%":
        if text[i] == "%":
            i = text.index("\n", i)
        i += 1
    return i


def expand_algtables(text, paper):
    out, i = [], 0
    call = "\\algtable{"
    while (k := text.find(call, i)) >= 0:
        out.append(text[i:k])
        label, j = group(text, k + len(call) - 1)
        caption, j = group(text, skip(text, j))
        name, j = group(text, skip(text, j))
        cap = "\\caption{" + caption + "}%\n  \\label{" + label + "}"
        body = read(paper, name)
        out.append(
            "{\\renewcommand{\\LTcap}{%\n  "
            + cap
            + "\\\\}%\n"
            + body
            + "}"
        )
        i = j
    out.append(text[i:])
    return "".join(out)


def flatten(paper):
    text = read(paper, "main")
    text = re.sub(
        r"\\newcommand\{\\algtable\}\[3\]\{[^\n]*\n[^\n]*\n", "", text
    )
    text = expand_algtables(text, paper)
    return INPUT.sub(lambda m: read(paper, m.group(1)), text) + "\n"


def main():
    paper, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "main.tex"), "w") as f:
        f.write(flatten(paper))
    shutil.copy(os.path.join(paper, "cubedraw.sty"), out)


if __name__ == "__main__":
    main()
