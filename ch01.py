"""Chapter 1: There Are Only 1,252 Graphs with up to 7 Vertices

Run: python3 ch01.py
"""
import networkx as nx

G = nx.Graph()
G.add_nodes_from([0, 1, 2, 3, 4])
G.add_edges_from([(0, 1), (0, 2), (1, 2), (2, 3)])

print("vertices", len(G))
print("edges", G.number_of_edges())
print("neighbors of 2", list(G[2]))
print("degrees", dict(G.degree))


from itertools import combinations


def grow(graphs):
    """All graphs with one more vertex, by shape"""
    n = len(graphs[0])
    found = {}
    for G in graphs:
        for k in range(n + 1):
            for friends in combinations(range(n), k):
                H = G.copy()
                H.add_node(n)
                for u in friends:
                    H.add_edge(n, u)
                # compare only within equal degrees
                ds = [d for _, d in H.degree]
                key = str(sorted(ds))
                same = found.setdefault(key, [])
                if not any(nx.is_isomorphic(H, F)
                           for F in same):
                    same.append(H)
    return sum(found.values(), [])


one = nx.Graph()
one.add_node(0)
level = [one]
for n in range(1, 7):
    print(f"n={n}: {2 ** (n * (n-1) // 2):7} graphs,",
          f"{len(level):4} shapes")
    level = grow(level)
print("n=7:", len(level), "shapes")


atlas = [G for G in nx.graph_atlas_g() if len(G) == 7]
print(len(atlas), "graphs in the atlas")
rest = list(atlas)
for G in level:
    for H in rest:
        if nx.is_isomorphic(G, H):
            rest.remove(H)
            break
print("graphs left without a partner:", len(rest))


"""Test a claim on every small graph"""
import networkx as nx

ALL = [G for G in nx.graph_atlas_g() if len(G) > 0]


def check(claim, graphs=ALL):
    """Find the first graph where claim(G) is false"""
    count = 0
    for G in graphs:
        count += 1
        if not claim(G):
            edges = [f"{u}-{v}" for u, v in G.edges]
            print(f"Counterexample, graph #{count}:",
                  f"{len(G)} vertices")
            print("Edges", *edges)
            return G
    print(f"True for all {count} graphs")


def handshake(G):
    total = sum(d for _, d in G.degree)
    return total == 2 * G.number_of_edges()


check(handshake)


def twins(G):
    """Do two vertices share a degree? (n >= 2)"""
    degrees = [d for _, d in G.degree]
    return len(G) < 2 or len(set(degrees)) < len(G)


check(twins)


from collections import defaultdict

for n in range(1, 8):
    groups = defaultdict(list)
    for G in ALL:
        if len(G) == n:
            key = [d for _, d in G.degree]
            key.sort(reverse=True)
            groups[tuple(key)].append(G)
    pairs = [k for k in groups if len(groups[k]) > 1]
    print(f"n={n}: {len(pairs)} shared lists")
    if n == 5:
        for key in pairs:
            print(key)
            for G in groups[key]:
                print("  ", list(G.edges))
