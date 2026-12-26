"""Chapter 9: The Four Color Proof That Stood for Eleven Years

Run: python3 ch09.py
"""
import networkx as nx


def chain(G, color, v, a, b):
    """Reachable from v through colors a and b only"""
    found, todo = {v}, [v]
    while todo:
        for u in G[todo.pop()]:
            if u not in found and color[u] in (a, b):
                found.add(u)
                todo.append(u)
    return found


def swap(G, color, v, a, b):
    """Swap colors a and b along v's chain"""
    new = dict(color)
    for u in chain(G, color, v, a, b):
        new[u] = b if color[u] == a else a
    return new


def kempe(G, ring, color):
    """Recolor so the ring uses at most 3 colors"""
    if len({color[u] for u in ring}) < 4:
        return color
    if len(ring) == 4:
        p, q, r, s = ring
        two = color[p], color[r]
        if r in chain(G, color, p, *two):
            p, two = q, (color[q], color[s])
        return swap(G, color, p, *two)
    # degree 5: rotate until red is 1st and 3rd
    while color[ring[0]] != color[ring[2]]:
        ring = ring[1:] + ring[:1]
    a, x, b, y, z = ring
    red = color[a]
    # steps 1 and 2
    for w in (y, z):
        two = color[x], color[w]
        if w not in chain(G, color, x, *two):
            return swap(G, color, x, *two)
    # step 3
    color = swap(G, color, b, red, color[z])
    return swap(G, color, a, red, color[y])


def rings(G):
    """vertex -> its neighbors in clockwise order"""
    ok, emb = nx.check_planarity(G)
    around = emb.neighbors_cw_order
    return {v: list(around(v)) for v in G}


def flips(G):
    """The maps you get by flipping one edge"""
    ring = rings(G)
    for a, b in G.edges:
        r = ring[a]
        i = r.index(b)
        c, d = r[i - 1], r[(i + 1) % len(r)]
        if not G.has_edge(c, d):
            H = G.copy()
            H.remove_edge(a, b)
            H.add_edge(c, d)
            yield H


def triangulations(n):
    """Every triangulated map with n vertices"""
    # first map: a path, all of it joined to s and t
    s, t = n - 2, n - 1
    G = nx.path_graph(n - 2)
    G.add_edges_from((v, s) for v in range(n - 2))
    G.add_edges_from((v, t) for v in range(n - 2))
    G.add_edge(s, t)
    found = [G]
    # new maps go on the end while we walk the list
    for G in found:
        for H in flips(G):
            if not any(nx.is_isomorphic(F, H)
                       for F in found):
                found.append(H)
    return found


print([len(triangulations(n)) for n in range(4, 10)])


def colorings(G, k, color={}):
    """All colorings with <= k colors, once each"""
    if len(color) == len(G):
        yield color
        return
    v = next(v for v in G if v not in color)
    used = len(set(color.values()))
    # a color already used, or just one new color
    for c in range(min(used + 1, k)):
        if all(color.get(u) != c for u in G[v]):
            new = {**color, v: c}
            yield from colorings(G, k, new)


def cases(n, k):
    """Every (map, removed vertex, ring, coloring)"""
    for G in triangulations(n):
        for v, ring in rings(G).items():
            if len(ring) <= 5:
                H = G.subgraph(set(G) - {v})
                for color in colorings(H, k):
                    yield H, v, ring, color


def test(step, n, k):
    """Run step on every case; return the failures"""
    count, failed = 0, []
    for H, v, ring, color in cases(n, k):
        count += 1
        new = step(H, ring, color)
        # guard: neighbors must never share a color
        for a, b in H.edges:
            assert new[a] != new[b]
        if len({new[u] for u in ring}) == k:
            failed.append((H, v, ring, color))
    print(f"{n} vertices: {count} cases, "
          f"{len(failed)} failures")
    return failed


for n in range(4, 9):
    test(kempe, n, 4)


failed = test(kempe, 9, 4)


# red, blue, green, yellow
NAME = "RBGY"
H, v, ring, color = failed[0]
print("removed vertex", v, " ring", ring)


def show(color):
    print(*(f"{u}{NAME[c]}"
            for u, c in sorted(color.items())))


show(color)
# step 3, first swap (red and yellow, from 1)
middle = swap(H, color, 1, 0, 3)
show(middle)
# second swap (red and green, from 3)
show(swap(H, middle, 3, 0, 2))


G = nx.Graph(H.edges)
G.add_edges_from((v, u) for u in ring)
answers = list(colorings(G, 4))
print(len(answers), "colorings")
show(answers[0])


def heawood(G, ring, color):
    """Recolor so the ring uses at most 4 colors"""
    if len({color[u] for u in ring}) < 5:
        return color
    p, q, r, s, t = ring
    two = color[p], color[r]
    if r in chain(G, color, p, *two):
        p, two = q, (color[q], color[s])
    return swap(G, color, p, *two)


for n in range(4, 10):
    test(heawood, n, 5)


def five_color(G):
    """5-color a plane graph, just as in the proof"""
    if len(G) == 0:
        return {}
    v = min(G, key=G.degree)
    H = G.subgraph(set(G) - {v})
    color = dict(five_color(H))
    color = heawood(H, rings(G)[v], color)
    around = {color[u] for u in G[v]}
    color[v] = min(set(range(5)) - around)
    return color


# 60 vertices: 5 nested 12-gons plus diagonals
G = nx.Graph()
for i in range(5):
    for j in range(12):
        G.add_edge((i, j), (i, (j + 1) % 12))
        if i < 4:
            G.add_edge((i, j), (i + 1, j))
            G.add_edge((i, j), (i + 1, (j + 1) % 12))
color = five_color(G)
print(nx.check_planarity(G)[0], len(G), "vertices")
print(all(color[a] != color[b] for a, b in G.edges))


for n in range(4, 10):
    maps = triangulations(n)
    ok = [G for G in maps
          if next(colorings(G, 4), None)]
    print(f"n={n}: maps {len(maps)},",
          f"colored {len(ok)}")
