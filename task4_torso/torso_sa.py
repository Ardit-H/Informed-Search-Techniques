"""Torso Decompositions (SpOC-3) - v2: min-degree + Simulated Annealing mbi gjithë permutacionin.

Vektori i vendimit: permutacion p[0..n-1] + pragu t. Torso = n-t vertekset e fundit.
Gjerësia e torsos = outdegree maksimal i vertekseve të torsos në grafin e mbushur
(fill-in nga eliminimi, njësoj si në përshkrimin e problemit).

Për një permutacion, gjerësia për prag t është  w(t) = max(outdeg[t..n-1]).
Cilësia e permutacionit = hypervolume me pikë reference (n, 501):
    HV = sum_t (501 - w(t))
Zgjidhja fillestare: eliminim lakmitar 'min-degree'. Pastaj Simulated Annealing: move = ndërrimi i
dy vertekseve në pozicione afër njëra-tjetrës (dritare +-30); objektivi = HV (maksimizohet).
Nga permutacioni më i mirë zgjedhim 20 pika jo-të-dominuara (t, w[t]).
Përdorimi:  python torso_sa.py <easy|medium> [sekonda]
"""
import json
import math
import random
import sys
import time

REF_W = 501


def load_graph(path):
    edges = [tuple(map(int, l.split())) for l in open(path) if l.strip()]
    n = max(max(e) for e in edges) + 1
    adj = [set() for _ in range(n)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    return n, adj


def outdegrees(adj, perm):
    """Simulon eliminimin sipas perm; kthen outdegree për çdo pozicion."""
    n = len(perm)
    pos = [0] * n
    for i, v in enumerate(perm):
        pos[v] = i
    later = [{u for u in adj[v] if pos[u] > pos[v]} for v in perm]   # fqinjët pas v
    out = [0] * n
    for i in range(n):
        nb = later[i]
        out[i] = len(nb)
        if len(nb) > 1:
            for u in nb:
                pu = pos[u]
                add = {w for w in nb if pos[w] > pu}
                if add:
                    later[pu] |= add
    return out


def widths(out):
    """w[t] = gjerësia e torsos që fillon në pozicionin t (maksimumi i prapme)."""
    w = [0] * len(out)
    m = 0
    for t in range(len(out) - 1, -1, -1):
        m = max(m, out[t])
        w[t] = m
    return w


def hypervolume_of(w):
    return sum(REF_W - min(x, REF_W) for x in w)


def min_degree_order(adj):
    n = len(adj)
    g = [set(a) for a in adj]
    alive = set(range(n))
    order = []
    while alive:
        v = min(alive, key=lambda x: len(g[x]))
        nb = g[v]
        for u in nb:
            g[u] |= nb - {u}
            g[u].discard(v)
        alive.discard(v)
        order.append(v)
    return order


def pareto_points(w, k=20):
    """Pikat jo-të-dominuara (t, w[t]); nëse janë më shumë se k, heqim pikën që e ul më pak
    sipërfaqen e dominuar derisa mbeten k."""
    n = len(w)
    pts = [(t, w[t]) for t in range(n) if t == 0 or w[t] < w[t - 1]]

    def area(ps):
        return sum((nxt[0] - t) * (REF_W - min(x, REF_W))
                   for (t, x), nxt in zip(ps, ps[1:] + [(n, 0)]))

    while len(pts) > k:
        i = max(range(len(pts)), key=lambda j: area(pts[:j] + pts[j + 1:]))
        pts.pop(i)
    return pts


def anneal(adj, seconds, seed=0, window=30):
    rnd = random.Random(seed)
    n = len(adj)
    perm = min_degree_order(adj)
    cur = hypervolume_of(widths(outdegrees(adj, perm)))
    best, best_perm = cur, perm[:]
    print(f"  min-degree HV={cur}")
    T0 = max(1.0, n * 0.05)
    start = time.time()
    it = 0
    while time.time() - start < seconds:
        T = T0 * (1 - (time.time() - start) / seconds) + 1e-3
        i = rnd.randrange(n)
        j = min(n - 1, max(0, i + rnd.randint(-window, window)))
        if i == j:
            continue
        perm[i], perm[j] = perm[j], perm[i]
        new = hypervolume_of(widths(outdegrees(adj, perm)))
        if new >= cur or rnd.random() < math.exp((new - cur) / T):
            cur = new
            if cur > best:
                best, best_perm = cur, perm[:]
        else:
            perm[i], perm[j] = perm[j], perm[i]
        it += 1
    print(f"  SA: {it} iteracione, HV={best}")
    return best_perm


def run(name, seconds):
    n, adj = load_graph(f"data/{name}.gr")
    print(f"{name}: n={n}")
    perm = anneal(adj, seconds)
    w = widths(outdegrees(adj, perm))
    pts = pareto_points(w)
    print("  pikat (t, gjerësia):", pts)
    with open(f"solution_{name}.json", "w") as f:
        json.dump([{"decisionVector": [perm + [t] for t, _ in pts], "problem": name,
                    "challenge": "spoc-3-torso-decompositions"}], f)


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "easy",
        float(sys.argv[2]) if len(sys.argv) > 2 else 60)
