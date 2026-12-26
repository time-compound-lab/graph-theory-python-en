"""Chapter 11: Matching, and Who Is Responsible When It Fails

Run: python3 ch11.py
"""
from itertools import combinations, permutations
from itertools import product
import random
import networkx as nx
from smallgraphs import ALL, check


def tables(n, m):
    """Every can-do table for n people and m jobs"""
    jobs = [frozenset(c) for k in range(m + 1)
            for c in combinations(range(m), k)]
    return product(jobs, repeat=n)


def everyone(can, m):
    """Can everyone get a different job?"""
    ways = permutations(range(m), len(can))
    return any(all(j in s for j, s in zip(p, can))
               for p in ways)


def hall(can):
    """Does every group S have |S| jobs or more?"""
    return all(len(frozenset().union(*S)) >= len(S)
               for k in range(1, len(can) + 1)
               for S in combinations(can, k))


for n, m in [(2, 2), (3, 3), (3, 4), (4, 4)]:
    count = same = 0
    for can in tables(n, m):
        count += 1
        same += everyone(can, m) == hall(can)
    print(f"{n} people, {m} jobs: {count} tables,",
          f"{same} agree")


def match(can):
    """can[person] = jobs -> (pairs, short group)"""
    # job -> the person who has it
    owner = {}

    def move(person, seen):
        """Find person a job; move others if needed"""
        for job in sorted(can[person]):
            if job in seen:
                continue
            seen.add(job)
            now = owner.get(job)
            if now is None or move(now, seen):
                owner[job] = person
                return True
        return False

    short = None
    for person in can:
        seen = set()
        if not move(person, seen) and short is None:
            short = {owner[j] for j in seen}
            short.add(person)
    return {p: j for j, p in owner.items()}, short


can = {"Ava": {"door", "cash"}, "Ben": {"door"},
       "Cam": {"cash"},
       "Dee": {"door", "cash", "host"}}
pairs, short = match(can)
print(pairs)
print("short group:", sorted(short))


def right(can, m):
    pairs, short = match(dict(enumerate(can)))
    if any(j not in can[p] for p, j in pairs.items()):
        return False
    if len(set(pairs.values())) != len(pairs):
        return False
    if short is None:
        return len(pairs) == len(can)
    jobs = frozenset().union(*(can[p] for p in short))
    # valid evidence, and as many pairs as possible
    best = max(k for k in range(len(can) + 1)
               for S in combinations(can, k)
               if everyone(S, m))
    return (len(jobs) < len(short)
            and len(pairs) == best)


print(all(right(can, 3) for can in tables(3, 3)),
      all(right(can, 4) for can in tables(4, 4)))


rng = random.Random(7)
deck = [n for n in range(1, 14) for _ in range(4)]
perfect = lucky = 0
for _ in range(1000):
    rng.shuffle(deck)
    piles = {i: set(deck[4 * i:4 * i + 4])
             for i in range(13)}
    pairs, short = match(piles)
    perfect += len(pairs) == 13
    # no second thoughts: take any rank still free
    used = set()
    for pile in piles.values():
        free = pile - used
        if free:
            used.add(min(free))
    lucky += len(used) == 13
print("with rearranging:   ", perfect)
print("without rearranging:", lucky)


def first_failure():
    for n in range(1, 5):
        for can in tables(n, n):
            enough = all(len(s) >= 2 for s in can)
            if enough and not everyone(can, n):
                return can


for i, s in enumerate(first_failure() or ()):
    print(f"person {i}: jobs {sorted(s)}")


def cover(G):
    """Fewest vertices that guard every edge"""
    for k in range(len(G) + 1):
        for S in combinations(G, k):
            if all(u in S or v in S
                   for u, v in G.edges):
                return k


def biggest(G):
    return len(nx.max_weight_matching(
        G, maxcardinality=True))


check(lambda G: biggest(G) == cover(G))
check(lambda G: not nx.is_bipartite(G)
      or biggest(G) == cover(G))
