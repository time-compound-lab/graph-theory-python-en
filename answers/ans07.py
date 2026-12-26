"""Answers to the exercises of Chapter 7 (Appendix A)

Run: python3 answers/ans07.py
This runs the code of Chapter 7 (ch07.py) silently, then goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch07.py").read_text(encoding="utf-8"))

for G in (K5, K33):
    H = nx.Graph(G)
    H.remove_edge(*next(iter(G.edges)))
    print(nx.check_planarity(H)[0])
