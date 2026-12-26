"""Chapter 13: Solving Problems with Flow: Schedules, Paths, and Pennant Races

Run: python3 ch13.py
"""
from itertools import combinations
import networkx as nx
from networkx.algorithms.flow import edmonds_karp
from smallgraphs import ALL, check


def pairs_by_flow(G):
    """Maximum bipartite matching by maximum flow"""
    side = nx.bipartite.color(G)
    D = nx.DiGraph()
    D.add_nodes_from("st")
    for v in G:
        if side[v] == 0:
            D.add_edge("s", v, capacity=1)
        else:
            D.add_edge(v, "t", capacity=1)
    for u, v in G.edges:
        if side[u] == 1:
            u, v = v, u
        D.add_edge(u, v, capacity=1)
    return nx.maximum_flow_value(D, "s", "t")


def by_matching(G):
    return len(nx.max_weight_matching(
        G, maxcardinality=True))


check(lambda G: not nx.is_bipartite(G)
      or pairs_by_flow(G) == by_matching(G))


days = ["Mon", "Tue", "Wed", "Thu", "Fri"]
free = {"Ava": ["Mon", "Tue", "Wed"],
        "Ben": ["Tue", "Wed", "Thu", "Fri"],
        "Cam": ["Mon", "Thu", "Fri"],
        "Dee": ["Mon", "Wed", "Fri"]}


def schedule(free, need, limit):
    D = nx.DiGraph()
    for p, ds in free.items():
        D.add_edge("s", p, capacity=limit)
        for d in ds:
            D.add_edge(p, d, capacity=1)
    for d in days:
        D.add_edge(d, "t", capacity=need)
    value, flow = nx.maximum_flow(
        D, "s", "t", flow_func=edmonds_karp)
    S, _ = nx.minimum_cut(
        D, "s", "t", flow_func=edmonds_karp)[1]
    table = {d: [p for p in free if flow[p].get(d)]
             for d in days}
    return value, table, S


value, table, S = schedule(free, 2, 3)
print("shifts filled", value, "/ 10")
for d in days:
    print(d, ", ".join(table[d]))

free["Ben"] = ["Tue", "Wed"]
value, table, S = schedule(free, 2, 3)
print("shifts filled", value, "/ 10")
print("short days", [d for d in days if d not in S])


def cut_edges(G, s, t):
    """Fewest edges whose removal separates s and t"""
    edges = list(G.edges)
    for k in range(len(edges) + 1):
        for gone in combinations(edges, k):
            H = G.copy()
            H.remove_edges_from(gone)
            if not nx.has_path(H, s, t):
                return k


def separate_paths(G, s, t):
    """Most paths sharing no edge (brute force)"""
    ways = [{frozenset(e) for e in zip(p, p[1:])}
            for p in nx.all_simple_paths(G, s, t)]

    def most(i, used):
        if i == len(ways):
            return 0
        best = most(i + 1, used)
        if not ways[i] & used:
            new = 1 + most(i + 1, used | ways[i])
            best = max(best, new)
        return best

    return most(0, frozenset())


def menger(G):
    return all(separate_paths(G, s, t)
               == cut_edges(G, s, t)
               for s, t in combinations(G, 2))


small = [G for G in ALL if len(G) <= 5]
check(menger, small)


def one_by_one(G, s, t):
    H, count = G.copy(), 0
    while nx.has_path(H, s, t):
        p = nx.shortest_path(H, s, t)
        H.remove_edges_from(zip(p, p[1:]))
        count += 1
    return count


def fake(G):
    return all(one_by_one(G, s, t)
               == nx.edge_connectivity(G, s, t)
               for s, t in combinations(G, 2))


H = check(fake)
if H is not None:
    for s, t in combinations(H, 2):
        a = one_by_one(H, s, t)
        b = nx.edge_connectivity(H, s, t)
        if a != b:
            print(f"{s} to {t}:",
                  f"one by one {a}, maximum {b}")


def well_chosen(G, s, t):
    """Choose best among tied shortest paths"""
    if not nx.has_path(G, s, t):
        return 0
    best = 0
    for p in nx.all_shortest_paths(G, s, t):
        H = G.copy()
        H.remove_edges_from(zip(p, p[1:]))
        best = max(best, 1 + well_chosen(H, s, t))
    return best


def fake2(G):
    return all(well_chosen(G, s, t)
               == nx.edge_connectivity(G, s, t)
               for s, t in combinations(G, 2))


check(fake2)
trap = nx.Graph(["sa", "ab", "bt", "ac", "cd", "dt",
                 "se", "ef", "fb"])
print(len(trap), "vertices: well chosen",
      well_chosen(trap, "s", "t"), " maximum",
      nx.edge_connectivity(trap, "s", "t"))


wins = {"Red": 71, "Blue": 67,
        "Green": 67, "Black": 64}
games = {("Red", "Blue"): 1, ("Red", "Green"): 5,
         ("Red", "Black"): 1, ("Blue", "Black"): 3,
         ("Green", "Black"): 1}


def chance(team, wins, games):
    """Return (still alive?, teams to blame)"""
    W = wins[team] + sum(
        k for g, k in games.items() if team in g)
    over = [x for x in wins if wins[x] > W]
    if over:
        return False, over
    D, total = nx.DiGraph(), 0
    D.add_nodes_from("st")
    for g, k in games.items():
        if team not in g:
            total += k
            D.add_edge("s", g, capacity=k)
            D.add_edge(g, g[0])
            D.add_edge(g, g[1])
    for x in wins:
        if x != team:
            D.add_edge(x, "t", capacity=W - wins[x])
    value, (S, _) = nx.minimum_cut(D, "s", "t")
    if value == total:
        return True, []
    return False, [x for x in wins if x in S]


for team in wins:
    print(team, *chance(team, wins, games))


import random


def by_all(team, wins, games):
    """Play out the remaining games in every way"""
    def play(rest, now):
        if not rest:
            return now[team] == max(now.values())
        (a, b), *rest = rest
        return any(play(rest, {**now, x: now[x] + 1})
                   for x in (a, b))

    rest = [g for g, k in games.items()
            for _ in range(k)]
    return play(rest, wins)


rng = random.Random(5)
same = lost = 0
for _ in range(300):
    w = {x: rng.randint(0, 4) for x in wins}
    g = {p: rng.randint(0, 2)
         for p in combinations(w, 2)}
    for x in w:
        ok, _ = chance(x, w, g)
        same += ok == by_all(x, w, g)
        most = w[x] + sum(
            k for p, k in g.items() if x in p)
        lost += not ok and most >= max(w.values())
print(same, "/ 1200")
print("out, though subtraction misses it:", lost)
