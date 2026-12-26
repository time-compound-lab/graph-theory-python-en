"""Chapter 5: Shortest Paths, and the One Line That Negative Weights Break

Run: python3 ch05.py
"""
from itertools import permutations, product
import heapq
import networkx as nx
from smallgraphs import ALL, check


def bfs(G, s):
    """Fewest edges from s to each vertex"""
    dist = {s: 0}
    wave = [s]
    while wave:
        new = []
        for v in wave:
            for u in G[v]:
                if u not in dist:
                    dist[u] = dist[v] + 1
                    new.append(u)
        wave = new
    return dist


def bfs_ok(G):
    for s in G:
        # brute force: look at every path
        best = {s: 0}
        for v in G:
            if v != s:
                ps = nx.all_simple_paths(G, s, v)
                n = [len(p) - 1 for p in ps]
                if n:
                    best[v] = min(n)
        if bfs(G, s) != best:
            return False
    return True


check(bfs_ok, [G for G in ALL if len(G) <= 6])


INF = float("inf")

def dijkstra(G, s, show=False):
    memo = {v: INF for v in G}
    memo[s] = 0
    done = set()
    while len(done) < len(G):
        rest = [v for v in G if v not in done]
        # step 1: the v with the smallest note
        v = min(rest, key=memo.get)
        # step 2: settle v
        done.add(v)
        # step 3: look at the edges out of v
        for u in G[v]:
            new = memo[v] + G[v][u]["weight"]
            if u not in done and new < memo[u]:
                memo[u] = new
        if show:
            print("settle", v, memo)
    return memo

road = nx.DiGraph()
road.add_weighted_edges_from([
    ("S", "A", 7), ("S", "B", 2), ("B", "A", 3),
    ("B", "C", 8), ("A", "C", 1), ("A", "D", 5),
    ("C", "D", 2)])
d = dijkstra(road, "S", show=True)


def length(G, path):
    return sum(G[a][b]["weight"]
               for a, b in zip(path, path[1:]))


def brute(G, s):
    """Shortest lengths (no negative cycle allowed)"""
    best = {v: INF for v in G}
    for k in range(len(G)):
        for p in permutations(set(G) - {s}, k):
            path = (s, *p)
            if nx.is_path(G, path):
                v, d = path[-1], length(G, path)
                best[v] = min(best[v], d)
    return best


def digraphs(n, weights):
    """Every choice of weights; None = no edge"""
    places = list(permutations(range(n), 2))
    for ws in product(weights, repeat=len(places)):
        G = nx.DiGraph()
        G.add_nodes_from(range(n))
        for (u, v), w in zip(places, ws):
            if w is not None:
                G.add_edge(u, v, weight=w)
        yield G


def negative_cycle(G):
    return any(length(G, (*c, c[0])) < 0
               for c in nx.simple_cycles(G))


def trial(step, weights):
    """Run step on all 3-vertex graphs"""
    count, bad = 0, []
    for G in digraphs(3, weights):
        if negative_cycle(G):
            continue
        count += 1
        if step(G, 0) != brute(G, 0):
            bad.append(G)
    print(count, "graphs, failures:", len(bad))
    return bad


trial(dijkstra, [None, 0, 1, 2, 3])
bad = trial(dijkstra, [None, -2, -1, 1, 2, 3])


def simple(G):
    ws = [w for *_, w in G.edges(data="weight")]
    return (len(ws), sum(w < 0 for w in ws),
            len(ws) - len(set(ws)), -min(ws))


G = min(bad, key=simple)
print(list(G.edges(data="weight")))
print("Dijkstra", dijkstra(G, 0))
print("correct ", brute(G, 0))


def shifted(G, s):
    """Shift to >= 0, route, measure originals"""
    ws = [w for *_, w in G.edges(data="weight")]
    c = -min(ws + [0])
    H = nx.DiGraph()
    H.add_nodes_from(G)
    for u, v, w in G.edges(data="weight"):
        H.add_edge(u, v, weight=w + c)
    answer = {v: INF for v in G}
    routes = nx.single_source_dijkstra_path(H, s)
    for v, p in routes.items():
        answer[v] = length(G, p)
    return answer


bad = trial(shifted, [None, -2, -1, 1, 2, 3])

G = nx.DiGraph()
G.add_weighted_edges_from(
    [(0, 1, -2), (1, 2, 2), (0, 2, 1)])
print("shifted", shifted(G, 0))
print("correct", brute(G, 0))


def bellman_ford(G, s):
    """Lengths; None if s reaches a negative cycle"""
    memo = {v: INF for v in G}
    memo[s] = 0
    for k in range(len(G)):
        old = dict(memo)
        for u, v, w in G.edges(data="weight"):
            memo[v] = min(memo[v], old[u] + w)
        if memo == old:
            return memo
    return None


trial(bellman_ford, [None, -2, -1, 1, 2, 3])

# check the negative-cycle verdict on every graph
wrong = 0
for G in digraphs(3, [None, -2, -1, 1, 2, 3]):
    H = G.subgraph(nx.descendants(G, 0) | {0})
    answer = bellman_ford(G, 0)
    wrong += (answer is None) != negative_cycle(H)
print("wrong verdicts on negative cycles:", wrong)


def fast_dijkstra(G, s):
    memo, done = {s: 0}, set()
    heap = [(0, s)]
    while heap:
        d, v = heapq.heappop(heap)
        if v in done:
            continue
        done.add(v)
        for u, e in G[v].items():
            new = d + e["weight"]
            if new < memo.get(u, INF):
                memo[u] = new
                heapq.heappush(heap, (new, u))
    return memo


# a 100 x 100 street grid, lengths 1-9 by formula
city = nx.DiGraph()
for x in range(100):
    for y in range(100):
        for a, b in [(x + 1, y), (x, y + 1)]:
            if a < 100 and b < 100:
                w = (x * 7 + y * 11 + a * b) % 9 + 1
                p, q = (x, y), (a, b)
                city.add_edge(p, q, weight=w)
                city.add_edge(q, p, weight=w)
d = fast_dijkstra(city, (0, 0))
print(len(d), "corners; corner to corner:", d[99, 99])
answer = nx.single_source_dijkstra_path_length(
    city, (0, 0))
print("same as networkx:", d == dict(answer))
