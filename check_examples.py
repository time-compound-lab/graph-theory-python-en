"""本文と図に手で書いた数・色が、本のコードの答えと合っているかを照らす。

使い方: python code/check_examples.py [本の場所]（cli.py validate が動かす）
"""
import re
import sys
from operator import attrgetter
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "code"))
sys.dont_write_bytecode = True
import networkx as nx  # noqa: E402

import fig_ch04  # noqa: E402
import fig_ch06  # noqa: E402
import fig_ch09  # noqa: E402
from smallgraphs import ALL  # noqa: E402
from pastetest import chapter  # noqa: E402

bad = []


def same(name, book, real):
    if book != real:
        bad.append(f"{name}：本 {book}／計算 {real}")


def text(n):
    f, = (ROOT / "manuscript").glob(f"*_ch{n:02d}.md")
    return f.read_text(encoding="utf-8")


def has(n, *phrases):
    for p in phrases:
        if p not in text(n):
            bad.append(f"第{n}章に「{p}」が無い（本文を直したら、この検査も直す）")


edges = lambda es: {frozenset(e[:2]) for e in es}

# 第1章：種類の数
same("1252 種類", 1252, len(ALL))
same("頂点ごと", [1, 2, 4, 11, 34, 156, 1044], [sum(len(G) == n for G in ALL) for n in range(1, 8)])

# 第4章：図4-1 の辺・重みと、最小全域木
c4 = chapter(4)
same("図4-1 の辺", {(frozenset(e[:2]), e[2]) for e in fig_ch04.TOWN},
     {(frozenset((u, v)), w) for u, v, w in c4["town"].edges(data="weight")})
same("図4-1 の木", edges(fig_ch04.TREE), edges(c4["kruskal"](c4["town"])))

# 第5章：手計算の表の最後と、図5-1 の辺
c5 = chapter(5)
same("第5章の答え", {"S": 0, "A": 5, "B": 2, "C": 6, "D": 8}, c5["dijkstra"](c5["road"], "S"))
src = (ROOT / "code/fig_ch05.py").read_text(encoding="utf-8")
fig = set(re.findall(r'\("(\w)", "(\w)", (\d+)\)', src))
same("図5-1 の辺", fig, {(u, v, str(w)) for u, v, w in c5["road"].edges(data="weight")})

# 第5章 5.4 節・図5-3：同点の選び方に頼らずに間違える例。5.7 節の版は 3 頂点では正しく、1 の先に 1 本足すと間違える
sys.path.insert(0, str(ROOT / "code"))
G = nx.DiGraph()
G.add_weighted_edges_from([(0, 1, 1), (0, 2, 2), (2, 1, -2)])
same("図5-3 の例", ({0: 0, 1: 1, 2: 2}, {0: 0, 1: 0, 2: 2}), (c5["dijkstra"](G, 0), c5["brute"](G, 0)))
same("図5-3 の数", True, 'es = [(0, 1, 1), (0, 2, 2), (2, 1, "−2")]' in src)
same("5.7 節の版（3 頂点）", True, c5["fast_dijkstra"](G, 0) == c5["brute"](G, 0))
G.add_edge(1, 3, weight=1)
same("5.7 節の版（4 頂点）", False, c5["fast_dijkstra"](G, 0) == c5["brute"](G, 0))

# 第6章：立方体の色
c6 = chapter(6)
same("図6-1 の辺", edges(fig_ch06.CUBE), edges(c6["cube"].edges) - {frozenset((0, 2))})
same("図6-1 の色", True, all(fig_ch06.SIDE[u] != fig_ch06.SIDE[v] for u, v in fig_ch06.CUBE))
sizes = [len(G) for G in ALL if not c6["fake"](G)]
same("三角形なしで 2 色にならない", [1, 3, 19], [sizes.count(n) for n in (5, 6, 7)])
has(6, "There are 3 with 6 vertices and 19 with 7")
# 証拠を返すアルゴリズムは、全部のグラフで本当の証拠を返す（輪のつなぎ順が逆で、五角形から先が輪でなかった）
same("奇閉路の証拠が正しい", [], [i for i, G in enumerate(ALL) if not c6["certified"](G)])

# 第8章：グレッチュのグラフの形
c8 = chapter(8)
G = c8["mycielski"](nx.cycle_graph(5))
same("グレッチュ", (11, 20, 4), (len(G), G.number_of_edges(), c8["chi"](G)))
crown = c8["crown"](4)
same("左右の線", 12, crown.number_of_edges())

# 第9章：図9-4〜9-6 の地図と色、本文の数
c9 = chapter(9)
H, v, around, color = c9["failed"][0]
same("失敗の数", 12, len(c9["failed"]))
same("図9-4 の地図", edges(fig_ch09.EDGES), edges(H.edges) | {frozenset((v, u)) for u in around})
same("図9-4 の色", fig_ch09.BEFORE, dict(color))
same("図9-5 の色", fig_ch09.MIDDLE, dict(c9["middle"]))
same("図9-6 の色", fig_ch09.AFTER, dict(c9["kempe"](H, around, color)))
forms = []
for K, w, r, _ in c9["failed"]:
    M = nx.Graph(K.edges)
    M.add_edges_from((w, u) for u in r)
    if not any(nx.is_isomorphic(M, F) for F in forms):
        forms.append(M)
same("落ちた地図の種類", 1, len(forms))
F = nx.fritsch_graph() if hasattr(nx, "fritsch_graph") else None
if F is not None:
    same("フリッチュのグラフ", True, nx.is_isomorphic(F, forms[0]))
total = sum(1 for n in range(4, 9) for _ in c9["cases"](n, 4))
same("8 頂点以下の通り数", 510, total)
has(9, "All 510 cases", "out of 1,576")

# 第10章：37 人の例外（形の上での検算）
c10 = chapter(10)
P = c10["circulant"](17, (1, 2, 4, 8))
same("17 人の例外", (3, 3), (c10["clique"](P), c10["clique"](nx.complement(P))))

# 第12章：図12-1 の容量とカット
c12 = chapter(12)
src = (ROOT / "code/fig_ch12.py").read_text(encoding="utf-8")
same("図12-1 の容量", {(a, b): int(w) for a, b, w in re.findall(r'\("([A-Z])", "([A-Z])", (\d+)\)', src)}, c12["example"])
same("例題の最大", (12, {"S", "A", "B", "D"}), c12["max_flow"](c12["example"], "S", "T"))

# 第13章：表と図13-3 の数
c13 = chapter(13)
wins, games = c13["wins"], c13["games"]
left = {x: sum(k for g, k in games.items() if x in g) for x in wins}
rows = re.findall(r"^\| (Red|Blue|Green|Black) \| (\d+) \| (\d+) \|$", text(13), re.M)
same("勝ち・残りの表", {(x, str(wins[x]), str(left[x])) for x in wins}, set(rows))
same("図13-3 の余り", {"Red": 0, "Green": 4, "Black": 7}, {x: wins["Blue"] + left["Blue"] - wins[x] for x in ("Red", "Green", "Black")})

same("図13-3 の試合", {"Red–Green": 5, "Red–Black": 1, "Green–Black": 1}, {"–".join(g): k for g, k in games.items() if "Blue" not in g})
has(13, "138 wins between them", "at least 143", "average of 71.5 wins", "Black can win at most 69 games")
same("13.5 節の本文の数", (138, 143, 69, 71), (wins["Red"] + wins["Green"], wins["Red"] + wins["Green"] + games["Red", "Green"],
                                      wins["Black"] + left["Black"], wins["Blue"] + left["Blue"]))
# 13.5 節の頭「残り試合が 4 つあるチームが、首位まであと 4 勝」
same("章の頭の数", (4, 4), (left["Blue"], wins["Red"] - wins["Blue"]))

# 第14章 14.3 節の表：うその定理の、最小の反例の大きさ（本の fake・first_failure から数え直す）
c2, c3, c7, c11 = chapter(2), chapter(3), chapter(7), chapter(11)
small = lambda claim: min(len(G) for G in ALL if not claim(G))
people = len(c11["first_failure"]())
table = {(int(a), b): int(n) for a, b, n in re.findall(r"^\| (\d+) \| (.+?) \| (\d+) vertices \|$", text(14), re.M)}
for n, word, real in [(2, "Hamiltonian", small(c2["fake"])), (3, "tree", small(c3["fake"])),
                      (6, "2 colors", small(c6["fake"])), (7, "planar", small(c7["fake"])),
                      (13, "shortest paths", small(c13["fake"])), (11, "Two choices", 2 * people)]:
    same(f"14.3 節の表（第{n}章）", [v for (a, b), v in table.items() if a == n and word in b], [real])
has(11, f"smallest counterexample has {people} people")
# 14.2 節：五角形 2 つを全部結んだ 10 頂点のグラフ
c14 = chapter(14)
J = nx.full_join(nx.cycle_graph(5), nx.cycle_graph(5), rename=("a", "b"))
same("10 頂点の反例", (10, 4, 6), (len(J), c14["omega"](J), c14["chi"](J)))
# 第2章・第8章：条件（つながっていること）の抜けたまとめは、うそになる
has(2, "- If the edges are all in one piece and exactly two vertices have odd degree")
has(8, "- For a connected graph that is neither complete nor an odd cycle")

# 付録D：対応表の networkx の関数は、本の関数と同じ引数で呼べて、同じ答えを返す
# （2026-12-26 読者レビュー【誤り】：行き先の要る dijkstra_path_length が並び、書いてあるとおりに呼ぶと TypeError だった）
f, = (ROOT / "manuscript").glob("*_appendix_d.md")
sheet = f.read_text(encoding="utf-8").split("## The Functions in This Book")[1].split("\n## ")[0]
pairs = dict(re.findall(r"^\| (.+?) \| `([\w.]+)` \|$", sheet, re.M)[1:])
road, town, odd = c5["road"], c4["town"], nx.cycle_graph(5)
can = {"p": ["a"], "q": ["b", "c"], "r": ["c"]}  # つながっていない割り当て表
jobs = nx.Graph([(p, j) for p in can for j in can[p]])
flow = nx.DiGraph()
for (u, w), k in c12["example"].items():
    flow.add_edge(u, w, capacity=k)
weight = lambda es: sum(e[2] for e in es)
split = lambda col: {frozenset(v for v in col if col[v] == k) for k in (0, 1)}


def proper(G, col):
    return set(col) == set(G) and all(col[u] != col[v] for u, v in G.edges)


# 左の欄 → networkx の関数 g を受け取り、本の関数と合うかを返す
TESTS = {
    "isomorphic?": lambda g: g(odd, nx.complement(odd)) and not g(odd, nx.path_graph(5)),
    "`euler_circuit`": lambda g: len(list(g(odd))) == len(c2["euler_circuit"](odd)) - 1 == 5,
    "`connected`": lambda g: all(g(G) == c3["connected"](G) for G in ALL),
    "`is_tree`": lambda g: all(g(G) == c3["is_tree"](G) for G in ALL),
    "`kruskal`, `prim`": lambda g: weight(g(town).edges(data="weight")) == weight(c4["kruskal"](town))
    == weight(c4["prim"](town)),
    "`bfs`": lambda g: dict(g(town, "A")) == c5["bfs"](town, "A"),
    "`dijkstra`": lambda g: g(road, "S")[0] == c5["dijkstra"](road, "S")
    == dict(getattr(nx, g.__name__ + "_path_length")(road, "S")),
    "`bellman_ford`": lambda g: g(road, "S")[0] == c5["bellman_ford"](road, "S")
    == dict(getattr(nx, g.__name__ + "_path_length")(road, "S")),
    "`two_color`": lambda g: split(g(nx.path_graph(5))) == split(c6["two_color"](nx.path_graph(5))[0]),
    "planar?": lambda g: g(nx.complete_graph(4))[0] and not g(nx.complete_graph(5))[0],
    "`greedy`": lambda g: proper(odd, g(odd)) and max(g(odd).values()) + 1 == c8["greedy"](odd, list(odd)),
    "`match`": lambda g: {p: j for p, j in g(jobs, top_nodes=can).items() if p in can} == c11["match"](can)[0],
    "`max_flow`": lambda g: g(flow, "S", "T")[0] == c12["max_flow"](c12["example"], "S", "T")[0],
    "`min_cut`": lambda g: g(flow, "S", "T")[0] == c12["min_cut"](c12["example"], "S", "T"),
}
same("付録D の対応表の行", set(TESTS), set(pairs))
for row, test in TESTS.items():
    name = pairs.get(row)
    if not name:
        continue
    mod = nx.bipartite if name == "hopcroft_karp_matching" else nx
    try:
        ok = test(attrgetter(name)(mod))
    except Exception as e:  # 書いてあるとおりに呼んで止まる
        ok = f"{type(e).__name__}: {e}"
    same(f"付録D の対応表 {row} → {name}", True, ok)

# 第14章：付録・表に書いた数
same("グラフの数", True, 1018997864 / 10000 > 86400 and 150 < 165091172592 / 10000 / 86400 < 200)

print("\n".join("✗ " + b for b in bad) if bad else "本文と図の数 OK")
sys.exit(bool(bad))
