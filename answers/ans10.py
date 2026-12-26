"""Answers to the exercises of Chapter 10 (Appendix A)

Run: python3 answers/ans10.py
This runs the code of Chapter 10 (ch10.py) silently, then goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch10.py").read_text(encoding="utf-8"))

G = nx.Graph([(0, 1), (1, 2), (0, 2),
              (3, 4), (4, 5), (3, 5)])
print(mono(G, 3))


places = list(combinations(range(5), 2))
count = 0
for bits in product([0, 1], repeat=10):
    G = nx.empty_graph(5)
    G.add_edges_from(
        e for e, b in zip(places, bits) if b)
    count += mono(G, 3) == 0
print(count)


def schur(n):
    """Must x + y = z occur within one color?"""
    def found(c):
        # c[x - 1] is the color of the number x
        return any(
            c[x - 1] == c[y - 1] == c[x + y - 1]
            for x in range(1, n)
            for y in range(x, n - x + 1))

    return all(found(c)
               for c in product("RB", repeat=n))


print(schur(4), schur(5))
