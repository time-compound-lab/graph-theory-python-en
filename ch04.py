"""Chapter 4: Minimum Spanning Trees, Where Greed Costs Nothing

Run: python3 ch04.py
"""
from itertools import combinations, permutations
from itertools import product
import random
import networkx as nx
from smallgraphs import ALL


def cost(T):
    return sum(w for *_, w in T)


def brute_mst(G):
    """The lightest of all the spanning trees"""
    best = None
    edges = list(G.edges(data="weight"))
    for T in combinations(edges, len(G) - 1):
        H = nx.Graph()
        H.add_nodes_from(G)
        H.add_weighted_edges_from(T)
        if nx.is_connected(H):
            if best is None or cost(T) < cost(best):
                best = T
    return set(best)


town = nx.Graph()
town.add_weighted_edges_from([
    ("A", "B", 4), ("A", "C", 3), ("B", "C", 2),
    ("B", "D", 6), ("C", "D", 7), ("C", "E", 8),
    ("D", "E", 5), ("D", "F", 1), ("E", "F", 9)])
T = brute_mst(town)
print(sorted(w for *_, w in T), "total", cost(T))


def weighted(G, order):
    H = nx.Graph()
    H.add_nodes_from(G)
    for (u, v), w in zip(G.edges, order):
        H.add_edge(u, v, weight=w)
    return H


def cut_ok(G):
    T = {frozenset(e[:2]) for e in brute_mst(G)}
    nodes = list(G)
    for k in range(1, len(G)):
        for S in combinations(nodes, k):
            crossing = [
                (w, frozenset((u, v)))
                for u, v, w in G.edges(data="weight")
                if (u in S) != (v in S)]
            if min(crossing)[1] not in T:
                return False
    return True


connected = [G for G in ALL
             if len(G) > 1 and nx.is_connected(G)]

# up to 4 vertices: every order of the weights
count = 0
for G in connected:
    if len(G) <= 4:
        m = G.number_of_edges()
        for order in permutations(range(1, m + 1)):
            assert cut_ok(weighted(G, order))
            count += 1
print("up to 4 vertices:", count, "cases, all true")

# 5 and 6 vertices: 5 random orders per graph
rng = random.Random(1)
count = 0
for G in connected:
    if len(G) in (5, 6):
        m = G.number_of_edges()
        order = list(range(1, m + 1))
        for _ in range(5):
            rng.shuffle(order)
            assert cut_ok(weighted(G, order))
            count += 1
print("5 or 6 vertices:", count, "cases, all true")


def kruskal(G):
    parent = {v: v for v in G}

    def leader(v):
        """The leader of the group that v is in"""
        while parent[v] != v:
            # leave a shortcut to the leader as we go
            parent[v] = parent[parent[v]]
            v = parent[v]
        return v

    T = []
    edges = sorted(G.edges(data="weight"),
                   key=lambda e: e[2])
    for u, v, w in edges:
        a, b = leader(u), leader(v)
        if a != b:
            parent[a] = b
            T.append((u, v, w))
    return T


for u, v, w in kruskal(town):
    print(u, v, w)


import heapq


def prim(G):
    s = next(iter(G))
    reached, T = set(), []
    # edges leading out; the lightest comes off first
    heap = [(0, None, s)]
    while heap:
        w, v, u = heapq.heappop(heap)
        if u in reached:
            continue
        reached.add(u)
        if v is not None:
            T.append((v, u, w))
        for x, d in G[u].items():
            if x not in reached:
                item = d["weight"], u, x
                heapq.heappush(heap, item)
    return T


print("Prim   ", [w for *_, w in prim(town)])
print("Kruskal", [w for *_, w in kruskal(town)])


rng = random.Random(2)
count = 0
for G in connected:
    if len(G) > 6:
        continue
    for _ in range(3):
        m = G.number_of_edges()
        ws = [rng.randint(1, 5) for _ in range(m)]
        H = weighted(G, ws)
        best = cost(brute_mst(H))
        assert cost(kruskal(H)) == best
        assert cost(prim(H)) == best
        count += 1
print(count, "cases, all match brute force")


def tree_paths_ok(G):
    T = nx.Graph()
    T.add_weighted_edges_from(kruskal(G))
    far = nx.floyd_warshall(G)
    near = nx.floyd_warshall(T)
    return all(far[u][v] == near[u][v]
               for u in G for v in G)


def first_bad():
    for G in connected:
        for top in range(1, 4):
            values = range(1, top + 1)
            m = G.number_of_edges()
            for ws in product(values, repeat=m):
                H = weighted(G, ws)
                if not tree_paths_ok(H):
                    return H


H = first_bad()
print(list(H.edges(data="weight")))
print("tree", kruskal(H))


def greedy_pairs(G):
    used, total = set(), 0
    edges = list(G.edges(data="weight"))
    edges.sort(key=lambda e: -e[2])
    for u, v, w in edges:
        if u not in used and v not in used:
            used |= {u, v}
            total += w
    return total


def best_pairs(G):
    M = nx.max_weight_matching(G)
    return sum(G[u][v]["weight"] for u, v in M)


line = nx.Graph()
line.add_weighted_edges_from(
    [(0, 1, 2), (1, 2, 3), (2, 3, 2)])
print("greedy", greedy_pairs(line))
print("best  ", best_pairs(line))
