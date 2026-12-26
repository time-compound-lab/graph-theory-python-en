"""Answers to the exercises of Chapter 11 (Appendix A)

Run: python3 answers/ans11.py
This runs the code of Chapter 11 (ch11.py) silently, then goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch11.py").read_text(encoding="utf-8"))

def independent(G):
    return max(k for k in range(len(G) + 1)
               for S in combinations(G, k)
               if not G.subgraph(S).edges)


check(lambda G: not nx.is_bipartite(G)
      or independent(G) == len(G) - biggest(G))
