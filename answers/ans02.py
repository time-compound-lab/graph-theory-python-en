"""Answers to the exercises of Chapter 2 (Appendix A)

Run: python3 answers/ans02.py
This runs the code of Chapter 2 (ch02.py) silently, then goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch02.py").read_text(encoding="utf-8"))

def fake3(G):
    least = min(d for _, d in G.degree)
    if not nx.is_connected(G) or least < 2:
        return True
    return hamilton(G) is not None


check(fake3)


def fake4(G):
    if len(G) < 3 or not nx.is_biconnected(G):
        return True
    return hamilton(G) is not None


check(fake4)
