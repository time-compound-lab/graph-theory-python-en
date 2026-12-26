"""Chapter 3: Six Ways to Say "Tree"

Run: python3 ch03.py
"""
import networkx as nx
from smallgraphs import ALL, check


def reach(G, s, cut=None):
    """Vertices reachable from s without edge cut"""
    found, todo = {s}, [s]
    while todo:
        v = todo.pop()
        for u in G[v]:
            if u not in found and {v, u} != cut:
                found.add(u)
                todo.append(u)
    return found


def connected(G):
    return len(reach(G, next(iter(G)))) == len(G)


def paths(G, v, goal, seen=()):
    """Every path from v to goal (no repeats)"""
    if v == goal:
        yield (*seen, v)
        return
    for u in G[v]:
        if u not in seen:
            yield from paths(G, u, goal, (*seen, v))


def has_cycle(G):
    """A second route between an edge's ends?"""
    return any(len(p) > 2 for u, v in G.edges
               for p in paths(G, u, v))


def is_tree(G):
    return connected(G) and not has_cycle(G)


print([sum(is_tree(G) for G in ALL if len(G) == n)
       for n in range(1, 8)])


def one_path(G):
    return all(len(list(paths(G, u, v))) == 1
               for u in G for v in G if u != v)


def fragile(G):
    return connected(G) and all(
        v not in reach(G, u, cut={u, v})
        for u, v in G.edges)


def full(G):
    def closes(u, v):
        H = G.copy()
        H.add_edge(u, v)
        return has_cycle(H)
    return not has_cycle(G) and all(
        closes(u, v) for u, v in nx.non_edges(G))


def six(G):
    right_size = G.number_of_edges() == len(G) - 1
    answers = {is_tree(G), one_path(G),
               fragile(G), full(G),
               connected(G) and right_size,
               not has_cycle(G) and right_size}
    return len(answers) == 1


check(six)


def fake(G):
    if G.number_of_edges() != len(G) - 1:
        return True
    return is_tree(G)


check(fake)


def spanning_tree(G):
    s = next(iter(G))
    T = nx.Graph()
    T.add_node(s)
    todo = [s]
    while todo:
        v = todo.pop()
        for u in G[v]:
            if u not in T:
                T.add_edge(v, u)
                todo.append(u)
    return T


def spans(G):
    if not connected(G):
        return True
    T = spanning_tree(G)
    inside = all(G.has_edge(u, v) for u, v in T.edges)
    return inside and set(T) == set(G) and is_tree(T)


check(spans)


from itertools import combinations


def labelled_trees(n):
    """Every tree on the vertices 0 to n-1"""
    places = list(combinations(range(n), 2))
    for edges in combinations(places, n - 1):
        T = nx.Graph()
        T.add_nodes_from(range(n))
        T.add_edges_from(edges)
        # description 5: connected, n-1 edges
        if connected(T):
            yield T


for n in range(2, 8):
    count = sum(1 for _ in labelled_trees(n))
    print(f"n={n}: trees {count:5} ",
          f"  n^(n-2) = {n ** (n - 2)}")


def encode(T):
    """Tree -> sequence of n-2 numbers"""
    T = T.copy()
    code = []
    while len(T) > 2:
        leaf = min(v for v in T if T.degree(v) == 1)
        neighbor, = T[leaf]
        code.append(neighbor)
        T.remove_node(leaf)
    return tuple(code)


T = nx.Graph([(0, 3), (1, 3), (2, 3), (3, 4), (4, 5)])
print(encode(T))


def decode(code):
    """Sequence of n-2 numbers -> tree"""
    n = len(code) + 2
    left, code = set(range(n)), list(code)
    T = nx.Graph()
    while code:
        leaf = min(left - set(code))
        T.add_edge(leaf, code.pop(0))
        left.remove(leaf)
    T.add_edge(*left)
    return T


T = decode((3, 3, 3, 4))
print(sorted(tuple(sorted(e)) for e in T.edges))


from itertools import product

for n in range(3, 7):
    trees = list(labelled_trees(n))
    back = all(decode(encode(T)).adj == T.adj
               for T in trees)
    codes = {encode(T) for T in trees}
    rows = set(product(range(n), repeat=n - 2))
    print(f"n={n}: {len(trees)} trees,",
          f"round trip {back},",
          f"all codes {codes == rows}")
