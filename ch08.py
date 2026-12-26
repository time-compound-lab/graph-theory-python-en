"""Chapter 8: Coloring, and How Much Greed Can Cost

Run: python3 ch08.py
"""
from itertools import permutations
import networkx as nx
from smallgraphs import ALL, check


def color_with(G, k, color={}):
    """A coloring with k colors, or None"""
    v = next((v for v in G if v not in color), None)
    if v is None:
        return color
    # trying one brand-new color is enough
    used = max(color.values(), default=-1) + 1
    for c in range(min(used + 1, k)):
        if all(color.get(u) != c for u in G[v]):
            done = color_with(G, k, {**color, v: c})
            if done:
                return done
    return None


def chi(G):
    k = 1
    while color_with(G, k) is None:
        k += 1
    return k


def greedy(G, order):
    color = {}
    for v in order:
        near = {color[u] for u in G[v] if u in color}
        c = 0
        while c in near:
            c += 1
        color[v] = c
    return max(color.values()) + 1


def delta(G):
    return max(d for _, d in G.degree)


check(lambda G: chi(G) <= delta(G) + 1)
small = [G for G in ALL if len(G) <= 6]
check(lambda G: all(greedy(G, p) == chi(G)
                    for p in permutations(G)), small)


def crown(n):
    G = nx.Graph()
    G.add_edges_from((("L", i), ("R", j))
                     for i in range(n)
                     for j in range(n) if i != j)
    return G


for n in (3, 5, 10, 100):
    G = crown(n)
    order = [(side, i) for i in range(n)
             for side in ("L", "R")]
    left = [("L", i) for i in range(n)]
    right = [("R", i) for i in range(n)]
    print(f"{2 * n:3} vertices:",
          f"bad order {greedy(G, order)} colors,",
          f"good order {greedy(G, left + right)}")


check(lambda G: any(greedy(G, p) == chi(G)
                    for p in permutations(G)), small)


from itertools import groupby, product


def by_degree(G):
    """Every order from high degree to low"""
    vs = sorted(G, key=lambda v: -G.degree(v))
    groups = [list(permutations(g))
              for _, g in groupby(vs, key=G.degree)]
    for parts in product(*groups):
        yield [v for part in parts for v in part]


check(lambda G: all(greedy(G, p) == chi(G)
                    for p in by_degree(G)), small)
G = check(lambda G: any(greedy(G, p) == chi(G)
                        for p in by_degree(G)))
print("needed:", chi(G), " by degree:",
      min(greedy(G, p) for p in by_degree(G)))
print(sorted((d for _, d in G.degree), reverse=True))


def mycielski(G):
    n = len(G)
    G = nx.convert_node_labels_to_integers(G)
    H = G.copy()
    for u, v in G.edges:
        H.add_edge(u + n, v)
        H.add_edge(v + n, u)
    H.add_edges_from((2 * n, v + n) for v in range(n))
    return H


G = nx.cycle_graph(5)
for _ in range(3):
    triangles = sum(nx.triangles(G).values()) // 3
    print(f"{len(G):2} vertices:",
          f"triangles {triangles}, colors {chi(G)}")
    G = mycielski(G)


def fake(G):
    if sum(nx.triangles(G).values()) > 0:
        return True
    return chi(G) <= 3


check(fake)


def brooks(G):
    n, m = len(G), G.number_of_edges()
    complete = m == n * (n - 1) // 2
    if complete or not nx.is_connected(G):
        return True
    ring = all(d == 2 for _, d in G.degree)
    if ring and n % 2 == 1:
        return True
    return chi(G) <= delta(G)


check(brooks)


def sudoku_graph():
    G = nx.Graph()
    cells = list(product(range(9), repeat=2))
    for a in cells:
        for b in cells:
            block = (a[0] // 3 == b[0] // 3
                     and a[1] // 3 == b[1] // 3)
            line = a[0] == b[0] or a[1] == b[1]
            if a < b and (line or block):
                G.add_edge(a, b)
    return G


def solve(G, color, k):
    """Complete a partial coloring with k colors"""
    def free(v):
        near = {color.get(u) for u in G[v]}
        return [c for c in range(1, k + 1)
                if c not in near]

    rest = [v for v in G if v not in color]
    if not rest:
        return color
    v = min(rest, key=lambda v: len(free(v)))
    for c in free(v):
        color[v] = c
        if solve(G, color, k):
            return color
        del color[v]
    return None


puzzle = """
..7..5.8.
...2..6..
.8..4....
9.......8
.1..67..4
.6.4.....
......3..
.2...8.96
...523...
"""
rows = puzzle.split()
start = {(r, c): int(x) for r, row in enumerate(rows)
         for c, x in enumerate(row) if x != "."}
G = sudoku_graph()
print("vertices", len(G),
      "edges", G.number_of_edges())
answer = solve(G, start, 9)
for r in range(9):
    print(*(answer[r, c] for c in range(9)))
