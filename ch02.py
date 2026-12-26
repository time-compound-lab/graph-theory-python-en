"""Chapter 2: One-Stroke Drawings Depend Only on Degrees

Run: python3 ch02.py
"""
import networkx as nx
from smallgraphs import ALL, check


def brute_circuit(G):
    """Is there an Euler circuit? Try every order."""
    if G.number_of_edges() == 0:
        return True
    start = next(v for v in G if G.degree(v) > 0)
    # known dead ends: (place, edges left)
    dead = set()

    def walk(v, left):
        if not left:
            return v == start
        if (v, left) in dead:
            return False
        for e in left:
            if v in e:
                u, = e - {v}
                if walk(u, left - {e}):
                    return True
        dead.add((v, left))
        return False

    edges = frozenset(frozenset(e) for e in G.edges)
    return walk(start, edges)


def one_piece(G):
    """Is the part that has edges all in one piece?"""
    H = G.subgraph(v for v in G if G.degree(v) > 0)
    return len(H) == 0 or nx.is_connected(H)


def euler(G):
    even = all(d % 2 == 0 for _, d in G.degree)
    return brute_circuit(G) == (one_piece(G) and even)


small = [G for G in ALL if len(G) <= 6]
check(euler, small)


def tour(left, s):
    """A closed walk from s to s (proof steps 1, 2)"""
    path = [s]
    v = s
    while left[v]:
        u = left[v].pop()
        left[u].remove(v)
        path.append(u)
        v = u
    return path


def euler_circuit(G):
    left = {v: set(G[v]) for v in G}
    s = next(v for v in G if left[v])
    circuit = tour(left, s)
    i = 0
    while i < len(circuit):
        w = circuit[i]
        if left[w]:
            # proof step 5: splice in a tour at w
            circuit[i:i + 1] = tour(left, w)
        else:
            i += 1
    return circuit


# five vertices, all joined (every degree is 4)
K5 = nx.complete_graph(5)
print(euler_circuit(K5))


def circuit_ok(G):
    even = all(d % 2 == 0 for _, d in G.degree)
    if G.number_of_edges() == 0 or not even:
        return True
    if not one_piece(G):
        return True
    c = euler_circuit(G)
    used = {frozenset(e) for e in zip(c, c[1:])}
    edges = {frozenset(e) for e in G.edges}
    return (used == edges and len(c) == len(edges) + 1
            and c[0] == c[-1])


check(circuit_ok)


def euler_path(G):
    odd = [v for v in G if G.degree(v) % 2]
    if not odd:
        return euler_circuit(G)
    a, b = odd
    H = G.copy()
    # the added vertex is named -1
    H.add_edges_from([(-1, a), (-1, b)])
    c = euler_circuit(H)[:-1]
    i = c.index(-1)
    return c[i + 1:] + c[:i]


# the "house": a square, both diagonals, a roof
house = nx.Graph([(0, 1), (1, 2), (2, 3), (3, 0),
                  (0, 2), (1, 3), (2, 4), (3, 4)])
odd = [v for v in house if house.degree(v) % 2]
print("odd vertices", odd)
print(euler_path(house))


from itertools import permutations


def hamilton(G):
    """Brute-force a Hamiltonian cycle (or None)"""
    if len(G) < 3:
        return None
    first, *rest = G
    for order in permutations(rest):
        c = (first, *order, first)
        if all(G.has_edge(*e) for e in zip(c, c[1:])):
            return c
    return None


def fake(G):
    even = all(d % 2 == 0 for _, d in G.degree)
    if len(G) < 3 or not even:
        return True
    if not nx.is_connected(G):
        return True
    return hamilton(G) is not None


check(fake)


def dirac(G):
    n = len(G)
    least = min(d for _, d in G.degree)
    if n < 3 or least < n / 2:
        return True
    return hamilton(G) is not None


check(dirac)


def weaker(G):
    n = len(G)
    least = min(d for _, d in G.degree)
    if n < 3 or least < (n - 1) / 2:
        return True
    return hamilton(G) is not None


check(weaker)
