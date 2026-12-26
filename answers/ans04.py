"""Answers to the exercises of Chapter 4 (Appendix A)

Run: python3 answers/ans04.py
This runs the code of Chapter 4 (ch04.py) silently, then goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch04.py").read_text(encoding="utf-8"))

def widest(G, u, v):
    """Lightest possible heaviest edge on a path"""
    return min(max(G[a][b]["weight"]
                   for a, b in zip(p, p[1:]))
               for p in nx.all_simple_paths(G, u, v))


rng = random.Random(4)
count = 0
for G in connected:
    if len(G) > 5:
        continue
    for _ in range(20):
        H = weighted(G, [rng.randint(1, 5)
                         for _ in G.edges])
        T = nx.Graph()
        T.add_weighted_edges_from(kruskal(H))
        for u, v in combinations(H, 2):
            assert widest(H, u, v) == widest(T, u, v)
        count += 1
print(count, "cases, all true")
