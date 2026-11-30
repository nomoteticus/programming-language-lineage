"""Check the time-respecting functions of the notebook (reach, chain lengths, betweenness)
against a brute-force enumeration of every time-respecting chain, on random small graphs with loops.

Run from the repository root:  python -X utf8 notebooks/build/check_chains.py
"""
import heapq, sys
from collections import defaultdict, deque
from pathlib import Path
import networkx as nx, numpy as np, pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from cells_code import CODE

source = CODE["measures_fn"]
source = source[:source.index("LABEL = {")]            # the function definitions only
rng = np.random.default_rng(7)
N_GRAPHS, worst = 400, 0.0
for g in range(N_GRAPHS):
    n = int(rng.integers(4, 8))
    ids = [f"v{i}" for i in range(n)]
    pairs = [(a, b) for a in ids for b in ids if a != b]
    m = int(rng.integers(n, min(len(pairs), 3 * n)))
    pick = rng.choice(len(pairs), m, replace=False)
    E = pd.DataFrame([(pairs[i][0], pairs[i][1], int(rng.integers(0, 4))) for i in pick],
                     columns=["from_id", "to_id", "t"])
    env = {"ids": ids, "defaultdict": defaultdict, "deque": deque, "heapq": heapq, "pd": pd, "np": np, "nx": nx}
    exec(source, env)
    steps, between = env["chains"](E)
    reach = env["reach"](E)

    out = defaultdict(list)
    for u, w, t in zip(E.from_id, E.to_id, E.t):
        out[u].append((w, t))
    brute = defaultdict(float)
    for s in ids:
        chains_to = defaultdict(list)                  # end language -> every chain from s that ends there
        stack = [([s], -1)]
        while stack:
            seq, last_t = stack.pop()
            if len(seq) - 1 >= n:                      # a shortest chain never has more than n - 1 ties
                continue
            for w, t in out[seq[-1]]:
                if t >= last_t:
                    chains_to[w].append(seq + [w])
                    stack.append((seq + [w], t))
        brute_steps = {v: min(len(q) - 1 for q in qs) for v, qs in chains_to.items() if v != s}
        assert brute_steps == steps[s], (g, s)
        assert set(brute_steps) == reach[s], (g, s)
        for v, qs in chains_to.items():
            if v == s:
                continue
            shortest = [q for q in qs if len(q) - 1 == brute_steps[v]]
            for q in shortest:
                assert len(set(q)) == len(q)           # a shortest chain never visits a language twice
                for x in q[1:-1]:
                    brute[x] += 1 / len(shortest)
    diff = max(abs(between[v] - brute.get(v, 0.0)) for v in ids)
    worst = max(worst, diff)
    assert diff < 1e-9, (g, diff)
print(f"{N_GRAPHS} random graphs with loops: reach, chain lengths and betweenness agree with brute force "
      f"(largest difference {worst:.1e}).")
