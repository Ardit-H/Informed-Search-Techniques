"""Torso Decompositions (SpOC-3) - v3: bitset + rinisje të rastësishme të min-degree.

Ndryshimet nga v2: grafi mbahet si bitset (int i Python-it për çdo vertex), kështu eliminimi është
shumë më i shpejtë (hard.gr: ~11 s -> ~0.6 s për një vlerësim), dhe në vend të SA mbi gjithë
permutacionin përdorim shumë rinisje të min-degree me zhurmë të rastësishme në tie-break;
mbahet permutacioni me HV më të madh.

Cilësia e permutacionit = hypervolume me pikë reference (n, 501):  HV = sum_t (501 - w(t)).
Përdorimi:  python torso_sa.py <easy|medium|hard> [sekonda]
"""
import json
import random
import sys
import time

REF_W = 501


def load_graph(path):
    edges = [tuple(map(int, l.split())) for l in open(path) if l.strip()]
    n = max(max(e) for e in edges) + 1
    g = [0] * n
    for u, v in edges:
        g[u] |= 1 << v
        g[v] |= 1 << u
    return n, g


def iter_bits(m):
    while m:
        low = m & -m
        yield low.bit_length() - 1
        m ^= low


def eliminate_vertex(g, v):
    """Eliminon v: fqinjët e tij formojnë klikë (fill-in); kthen outdegree të v."""
    nb = g[v]
    bv = ~(1 << v)
    for u in iter_bits(nb):
        g[u] = (g[u] | nb) & bv & ~(1 << u)
    return nb.bit_count()


def outdegrees(g, order):
    """Outdegree i çdo vertexi sipas renditjes `order` (g i dhënë nuk ndryshohet)."""
    g = list(g)
    return [eliminate_vertex(g, v) for v in order]


def widths(out):
    """w[t] = gjerësia e torsos që fillon në pozicionin t (maksimumi i prapme)."""
    w = [0] * len(out)
    m = 0
    for t in range(len(out) - 1, -1, -1):
        m = max(m, out[t])
        w[t] = m
    return w


def hypervolume_of(out):
    s, m = 0, 0
    for x in reversed(out):
        m = max(m, x)
        s += REF_W - min(m, REF_W)
    return s


def greedy_order(g0, rnd, noise):
    """Min-degree me zhurmë të rastësishme në tie-break (noise=0 -> deterministik)."""
    g = list(g0)
    deg = [x.bit_count() for x in g]
    alive = list(range(len(g)))
    order = []
    while alive:
        if noise:
            v = min(alive, key=lambda x: deg[x] + noise * rnd.random())
        else:
            v = min(alive, key=deg.__getitem__)
        alive.remove(v)
        order.append(v)
        nb = g[v]
        bv = ~(1 << v)
        for u in iter_bits(nb):
            g[u] = (g[u] | nb) & bv & ~(1 << u)
            deg[u] = g[u].bit_count()
    return order


def pareto_points(out, k=20):
    """k pika jo-të-dominuara (t, w[t]) që maksimizojnë sipërfaqen e dominuar."""
    n = len(out)
    w = widths(out)
    pts = [(t, w[t]) for t in range(n) if t == 0 or w[t] < w[t - 1]]

    def area(ps):
        return sum((nxt[0] - t) * (REF_W - min(x, REF_W))
                   for (t, x), nxt in zip(ps, ps[1:] + [(n, 0)]))

    while len(pts) > k:                    # hiq pikën që e ul më pak sipërfaqen
        i = max(range(len(pts)), key=lambda j: area(pts[:j] + pts[j + 1:]))
        pts.pop(i)
    return pts


def run(name, seconds):
    n, g = load_graph(f"data/{name}.gr")
    rnd = random.Random(0)
    print(f"{name}: n={n}")
    best_order, best_hv = None, -1
    t0 = time.time()
    r = 0
    while r == 0 or time.time() - t0 < seconds:
        order = greedy_order(g, rnd, noise=0 if r == 0 else 1.0)
        hv = hypervolume_of(outdegrees(g, order))
        if r == 0:
            print(f"  min-degree HV={hv}", flush=True)
        if hv > best_hv:
            best_order, best_hv = order, hv
        r += 1
    print(f"  {r} rinisje, HV më i mirë={best_hv}")
    pts = pareto_points(outdegrees(g, best_order))
    print("  pikat (t, gjerësia):", pts)
    with open(f"solution_{name}.json", "w") as f:
        json.dump([{"decisionVector": [best_order + [t] for t, _ in pts], "problem": name,
                    "challenge": "spoc-3-torso-decompositions"}], f)


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "easy",
        float(sys.argv[2]) if len(sys.argv) > 2 else 60)
