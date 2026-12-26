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
