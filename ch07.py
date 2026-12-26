"""Chapter 7: Planar Graphs and Euler's Formula

Run: python3 ch07.py
"""
from itertools import combinations
import networkx as nx
from smallgraphs import ALL, check


def faces(G):
    """Every face, as a list of the vertices on it"""
    planar, emb = nx.check_planarity(G)
    left = {(u, v) for u in G for v in G[u]}
    found = []
    while left:
        u, v = start = min(left)
        face = []
        while True:
            face.append(u)
            left.remove((u, v))
            # at v, turn to the one listed after u
            u, v = v, emb[v][u]["ccw"]
            if (u, v) == start:
                break
        found.append(face)
    return found


cube = nx.Graph([(0, 1), (1, 2), (2, 3), (3, 0),
                 (4, 5), (5, 6), (6, 7), (7, 4),
                 (0, 4), (1, 5), (2, 6), (3, 7)])
for face in faces(cube):
    print(face)


def euler(G):
    if not nx.is_connected(G) or len(G) == 1:
        return True
    if not nx.check_planarity(G)[0]:
        return True
    V, E = len(G), G.number_of_edges()
    return V - E + len(faces(G)) == 2


check(euler)


def bounds(G):
    if len(G) < 3 or not nx.check_planarity(G)[0]:
        return True
    few = G.number_of_edges() <= 3 * len(G) - 6
    return few and min(d for _, d in G.degree) <= 5


check(bounds)


def fake(G):
    V, E = len(G), G.number_of_edges()
    if V < 3 or E > 3 * V - 6:
        return True
    return nx.check_planarity(G)[0]


found = check(fake)
houses = nx.complete_bipartite_graph(3, 3)
print("Same shape as the three houses?",
      nx.is_isomorphic(found, houses))
sizes = [len(G) for G in ALL if not fake(G)]
print([sizes.count(n) for n in range(1, 8)])


K5 = nx.complete_graph(5)
K33 = nx.complete_bipartite_graph(3, 3)


def contains(G, H):
    """Can deleting parts of G leave H?"""
    m = nx.isomorphism.GraphMatcher(G, H)
    return m.subgraph_is_monomorphic()


def bad_inside(G):
    """Contract edges, looking for K5 or K33"""
    if len(G) < 5 or G.number_of_edges() < 9:
        return False
    if contains(G, K5) or contains(G, K33):
        return True
    return any(bad_inside(nx.contracted_edge(
        G, e, self_loops=False, copy=True))
        for e in G.edges)


def wagner(G):
    return nx.check_planarity(G)[0] != bad_inside(G)


check(wagner)
print("nonplanar graphs",
      [sum(not nx.check_planarity(G)[0]
           for G in ALL if len(G) == n)
       for n in range(1, 8)])


from fractions import Fraction as Q

for p in range(3, 10):
    for q in range(3, 10):
        r = Q(1, p) + Q(1, q) - Q(1, 2)
        if r > 0:
            E = 1 / r
            V, F = 2 * E / q, 2 * E / p
            print(f"{p}-gons, {q} at a corner:",
                  f"V={V} E={E} F={F}")
