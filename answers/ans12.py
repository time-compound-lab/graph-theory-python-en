"""Answers to the exercises of Chapter 12 (Appendix A)

Run: python3 answers/ans12.py
This runs the code of Chapter 12 (ch12.py) silently, then goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch12.py").read_text(encoding="utf-8"))

left = dict(example)
for u, v in example:
    left[v, u] = 0
while path := find_path(left, "S", "T"):
    amount = min(left[e] for e in path)
    for u, v in path:
        left[u, v] -= amount
        left[v, u] += amount
    print("S" + "".join(v for _, v in path), amount)


import random

rng = random.Random(1)


def fails(cap, n):
    return (naive(cap, 0, n - 1)
            < min_cut(cap, 0, n - 1))


def search(n):
    """A network where even shortest-first fails"""
    for _ in range(20000):
        cap = {(u, v): 1 for u in range(n - 1)
               for v in range(1, n)
               if u != v and rng.random() < 0.35}
        if fails(cap, n):
            for e in list(cap):
                less = {f: 1 for f in cap if f != e}
                if fails(less, n):
                    cap = less
            return cap


for n in (5, 6):
    found = search(n)
    print(f"n={n}:", *sorted(found or ["none"]))
