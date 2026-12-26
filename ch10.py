"""Chapter 10: Among Any Six People

Run: python3 ch10.py
"""
from itertools import combinations, product
from collections import Counter
from math import comb
import random
import networkx as nx
from smallgraphs import ALL, check


def mono(G, k):
    """Number of k-sets all joined or all unjoined"""
    count = 0
    for group in combinations(G, k):
        pairs = list(combinations(group, 2))
        links = sum(v in G[u] for u, v in pairs)
        if links == 0 or links == len(pairs):
            count += 1
    return count


six = [G for G in ALL if len(G) == 6]
check(lambda G: mono(G, 3) > 0, six)
five = [G for G in ALL if len(G) == 5]
check(lambda G: mono(G, 3) > 0, five)
print("exceptions with 5 people:",
      sum(mono(G, 3) == 0 for G in five))


count = Counter(mono(G, 3) for G in six)
for k in sorted(count):
    print(f"{k:2} triangles: {count[k]:3} graphs")


def bound(s, t):
    if s == 2:
        return t
    if t == 2:
        return s
    return bound(s - 1, t) + bound(s, t - 1)


for s, t in [(3, 3), (3, 4), (4, 4), (5, 5)]:
    print(f"R({s},{t}) <= {bound(s, t)}")


def circulant(n, steps):
    """n people in a circle; join those steps apart"""
    G = nx.Graph()
    G.add_nodes_from(range(n))
    G.add_edges_from((i, (i + d) % n)
                     for i in range(n) for d in steps)
    return G


def escape(n, s, t):
    """A circle: no s friends and no t strangers"""
    half = range(1, n // 2 + 1)
    for k in range(len(half) + 1):
        for steps in combinations(half, k):
            G = circulant(n, steps)
            C = nx.complement(G)
            if (clique(G) < s and clique(C) < t):
                return steps


def clique(G):
    return max(len(c) for c in nx.find_cliques(G))


for n, s, t in [(5, 3, 3), (8, 3, 4), (17, 4, 4),
                (18, 4, 4)]:
    print(f"{n} people, exception to R({s},{t}):",
          escape(n, s, t))


for n in (6, 17, 43):
    m = comb(n, 2)
    print(f"{n} people: 2 to the {m} has",
          f"{len(str(2 ** m))} digits")


for p in (5, 13, 17, 29, 37, 41):
    squares = {x * x % p for x in range(1, p)}
    G = circulant(p, squares)
    C = nx.complement(G)
    print(f"{p} people: most friends {clique(G)},",
          f"most strangers {clique(C)}")


def average(n, k):
    return comb(n, k) * 2 / 2 ** comb(k, 2)


for k in (4, 5, 10, 20):
    n = k
    while average(n + 1, k) < 1:
        n += 1
    print(f"{n} people can avoid a group of {k}")

rng = random.Random(1)
hits = [mono(nx.gnp_random_graph(8, 0.5, seed=rng), 4)
        for _ in range(4000)]
print("groups of 4: mean", sum(hits) / len(hits),
      "formula", average(8, 4))
print("parties with none at all:", hits.count(0))
