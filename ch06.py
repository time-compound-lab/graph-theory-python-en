"""Chapter 6: If Two Colors Fail, There Is an Odd Loop

Run: python3 ch06.py
"""
from itertools import product
import networkx as nx
from smallgraphs import ALL, check


def two_colorable(G):
    """Try every way to use 2 colors"""
    nodes = list(G)
    for colors in product([0, 1], repeat=len(G)):
        c = dict(zip(nodes, colors))
        if all(c[u] != c[v] for u, v in G.edges):
            return True
    return False


def odd_cycle(G):
    """Is there an odd cycle? Try every path."""
    for u, v in G.edges:
        for p in nx.all_simple_paths(G, u, v):
            # p plus edge vu: a cycle of length len(p)
            if len(p) % 2 == 1:
                return True
    return False


check(lambda G: two_colorable(G) != odd_cycle(G))


def two_color(G):
    """Return (coloring, None) or (None, odd cycle)"""
    color, parent = {}, {}
    for s in G:
        if s in color:
            continue
        color[s], parent[s] = 0, None
        wave = [s]
        for u in wave:
            for v in G[u]:
                if v not in color:
                    color[v] = 1 - color[u]
                    parent[v] = u
                    wave.append(v)
                elif color[v] == color[u]:
                    loop = odd_loop(parent, u, v)
                    return None, loop
    return color, None


def odd_loop(parent, u, v):
    """Follow parents up from u and v; join them"""
    def up(x):
        line = [x]
        while parent[line[-1]] is not None:
            line.append(parent[line[-1]])
        return line

    a, b = up(u), up(v)
    w = next(x for x in a if x in b)
    left = a[:a.index(w) + 1]
    right = b[:b.index(w)]
    return left[::-1] + right


cube = nx.Graph([(0, 1), (1, 2), (2, 3), (3, 0),
                 (4, 5), (5, 6), (6, 7), (7, 4),
                 (0, 4), (1, 5), (2, 6), (3, 7)])
print(two_color(cube)[0])
# add a diagonal to one face of the cube
cube.add_edge(0, 2)
print(two_color(cube)[1])


def certified(G):
    color, loop = two_color(G)
    if color is not None:
        return len(color) == len(G) and all(
            color[u] != color[v] for u, v in G.edges)
    ring = zip(loop, loop[1:] + loop[:1])
    return (len(loop) % 2 == 1
            and len(set(loop)) == len(loop)
            and all(G.has_edge(*e) for e in ring))


check(certified)


def no_triangle(G):
    return sum(nx.triangles(G).values()) == 0


def fake(G):
    return not no_triangle(G) or two_colorable(G)


check(fake)
bad = [G for G in ALL if not fake(G)]
sizes = [len(G) for G in bad]
print([sizes.count(n) for n in range(1, 8)])


for n in range(2, 8):
    free = [G for G in ALL if len(G) == n
            and no_triangle(G)]
    most = max(G.number_of_edges() for G in free)
    top = [G for G in free
           if G.number_of_edges() == most]
    print(f"n={n}: at most {most} edges",
          f"({n * n / 4}), {len(top)} shape, 2-color",
          two_colorable(top[0]))


def consistent(claims):
    """Can these "we're on opposite sides" fit?"""
    color, loop = two_color(nx.Graph(claims))
    if loop is None:
        side = [v for v in color if color[v] == 0]
        return "OK. One side: " + ", ".join(side)
    return "Contradiction: " + ", ".join(loop)


claims = [("Ann", "Bob"), ("Bob", "Cal"),
          ("Cal", "Deb"), ("Deb", "Eli")]
print(consistent(claims))
print(consistent(claims + [("Eli", "Ann")]))
