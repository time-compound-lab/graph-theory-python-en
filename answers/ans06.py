"""Answers to the exercises of Chapter 6 (Appendix A)

Run: python3 answers/ans06.py
This runs the code of Chapter 6 (ch06.py) silently, then goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch06.py").read_text(encoding="utf-8"))

def ways(G):
    """Number of 2-colorings (colors are named)"""
    vs = list(G)
    count = 0
    for colors in product([0, 1], repeat=len(vs)):
        c = dict(zip(vs, colors))
        count += all(c[u] != c[v] for u, v in G.edges)
    return count


def formula(G):
    c = nx.number_connected_components(G)
    return not two_colorable(G) or ways(G) == 2 ** c


check(formula)
