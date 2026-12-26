"""Chapter 12: Maximum Flow, Where the Narrowest Point Sets the Limit

Run: python3 ch12.py
"""
from itertools import combinations, product
import networkx as nx


def min_cut(cap, s, t):
    """Check every cut, return the least capacity"""
    rest = {v for e in cap for v in e} - {s, t}
    best = None
    for k in range(len(rest) + 1):
        for side in combinations(rest, k):
            S = {s, *side}
            c = sum(w for (u, v), w in cap.items()
                    if u in S and v not in S)
            best = c if best is None else min(best, c)
    return best


def find_path(left, s, t):
    """Shortest s-t path along edges with room left"""
    came = {s: None}
    todo = [s]
    for v in todo:
        for (a, b), w in left.items():
            if a == v and w > 0 and b not in came:
                came[b] = v
                todo.append(b)
    if t not in came:
        return None
    path = [t]
    while path[-1] != s:
        path.append(came[path[-1]])
    path.reverse()
    return list(zip(path, path[1:]))


def naive(cap, s, t):
    """Just fill open paths (never undo)"""
    left, total = dict(cap), 0
    while path := find_path(left, s, t):
        amount = min(left[e] for e in path)
        for e in path:
            left[e] -= amount
        total += amount
    return total


PLACES = ["sa", "sb", "ab", "ba", "at", "bt", "st"]


def networks():
    for ws in product(range(3), repeat=len(PLACES)):
        yield {(e[0], e[1]): w
               for e, w in zip(PLACES, ws)}


def compare(method):
    bad = [cap for cap in networks()
           if method(cap, "s", "t")
           != min_cut(cap, "s", "t")]
    print("2187 networks, mismatches:", len(bad))
    return bad


bad = compare(naive)


def paths(left, v, t, seen=()):
    """Every path with room left"""
    if v == t:
        yield []
        return
    for (a, b), w in left.items():
        if a == v and w > 0 and b not in seen:
            for p in paths(left, b, t, (*seen, v)):
                yield [(a, b), *p]


def worst(cap, s, t):
    """The worst flow over every choice of paths"""
    results = []
    for p in paths(cap, s, t):
        amount = min(cap[e] for e in p)
        left = {e: w - amount if e in p else w
                for e, w in cap.items()}
        results.append(amount + worst(left, s, t))
    return min(results, default=0)


bad = compare(worst)
smallest = min(bad, key=lambda c: sum(c.values()))
print(*(u + v for (u, v), w in smallest.items() if w))
print("worst", worst(smallest, "s", "t"), " cut",
      min_cut(smallest, "s", "t"))


def max_flow(cap, s, t):
    """Return (max flow, vertices on s's side)"""
    left = dict(cap)
    for u, v in cap:
        left.setdefault((v, u), 0)
    total = 0
    while path := find_path(left, s, t):
        amount = min(left[e] for e in path)
        for u, v in path:
            left[u, v] -= amount
            left[v, u] += amount
        total += amount
    # no path left: what s can reach is a minimum cut
    side = {s}
    grow = True
    while grow:
        new = {v for (u, v), w in left.items()
               if w > 0 and u in side} - side
        side |= new
        grow = bool(new)
    return total, side


compare(lambda cap, s, t: max_flow(cap, s, t)[0])

example = {("S", "A"): 10, ("S", "B"): 5,
           ("A", "B"): 4, ("A", "C"): 5,
           ("B", "D"): 8, ("C", "D"): 3,
           ("C", "T"): 6, ("D", "T"): 7}
total, side = max_flow(example, "S", "T")
print("max", total, " S side", sorted(side))


cut = [(e, w) for e, w in example.items()
       if e[0] in side and e[1] not in side]
print(cut, "total", sum(w for _, w in cut))


def count_steps(cap, s, t, choose):
    left = dict(cap)
    for u, v in cap:
        left.setdefault((v, u), 0)
    steps = 0
    while path := choose(left, s, t):
        amount = min(left[e] for e in path)
        for u, v in path:
            left[u, v] -= amount
            left[v, u] += amount
        steps += 1
    return steps


def longest(left, s, t):
    """On purpose, pick the longest detour"""
    found = paths(left, s, t)
    return max(found, key=len, default=None)


for M in (10, 100, 1000):
    cap = {("s", "a"): M, ("s", "b"): M,
           ("a", "b"): 1,
           ("a", "t"): M, ("b", "t"): M}
    a = count_steps(cap, "s", "t", find_path)
    b = count_steps(cap, "s", "t", longest)
    print(f"capacity {M:4}: shortest first {a},",
          f"longest first {b}")


import random

rng = random.Random(3)
same = 0
for _ in range(200):
    n = rng.randint(5, 9)
    cap = {}
    for u in range(n):
        for v in range(n):
            if u != v and rng.random() < 0.4:
                cap[u, v] = rng.randint(1, 20)
    G = nx.DiGraph()
    G.add_nodes_from(range(n))
    for (u, v), w in cap.items():
        G.add_edge(u, v, capacity=w)
    total, side = max_flow(cap, 0, n - 1)
    cut = sum(w for (u, v), w in cap.items()
              if u in side and v not in side)
    answer = nx.maximum_flow_value(G, 0, n - 1)
    same += total == cut == answer
print(same, "/ 200")
