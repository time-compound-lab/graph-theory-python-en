"""Answers to the exercises of Chapter 1 (Appendix A)

Run: python3 answers/ans01.py
This runs the code of Chapter 1 (ch01.py) silently, then goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch01.py").read_text(encoding="utf-8"))

def one_short(n):
    m = n * (n - 1) // 2 - 1
    return [G for G in ALL if len(G) == n
            and G.number_of_edges() == m]


print([len(one_short(n)) for n in range(2, 8)])


check(lambda G: nx.is_connected(G)
      or nx.is_connected(nx.complement(G)))


def one_pair(G):
    return len({d for _, d in G.degree}) == len(G) - 1


for G in ALL:
    if len(G) == 5 and one_pair(G):
        print(sorted(d for _, d in G.degree))
        print("  ", *(f"{u}-{v}" for u, v in G.edges))


for n in range(4, 8):
    print(n, sum(nx.is_isomorphic(G, nx.complement(G))
                 for G in ALL if len(G) == n))
