"""Torso Decompositions (SpOC-3) - metaheuristikë: Randomized Greedy + Simulated Annealing.

Vektori i vendimit: permutacion p[0..n-1] + pragu t. Torso = n-t vertekset e fundit.
Gjerësia e torsos = outdegree maksimal i vertekseve të torsos në grafin e mbushur
(fill-in nga eliminimi sipas përshkrimit të problemit).

Dy objektiva: minimizo t (torso sa më i madh) dhe minimizo gjerësinë.

Qasja:
  1. Për një permutacion, gjerësia për prag t është w(t) = max(outdeg[t..n-1]).
     Cilësia e permutacionit = hypervolume me pikë reference (n, 501):
         HV = sum_t (501 - w(t))      (maksimizohet)
  2. Zgjidhja fillestare: eliminim 'min-degree' (me tie-break/zhurmë të rastësishme,
     disa rinisje - zgjidhet më e mira).
  3. Simulated Annealing mbi renditjen e 'bërthamës' (CORE_SIZE vertekset e fundit,
     pjesa e dendur ku ndodh gjerësia maksimale). Move: swap ose insertion.
  4. Nga permutacioni më i mirë zgjedhim 20 pika jo-të-dominuara (t, w(t)).

Grafi mbahet si bitset (int i Python-it për çdo vertex) që eliminimi të jetë i shpejtë.
Përdorimi:  python torso_sa.py <easy|medium|hard> [sekonda]
"""
import json
import math
import random
import sys
import time

REF_W = 501
CORE_SIZE = {"easy": 150, "medium": 400, "hard": 550}
# id-të e problemeve në formatin e dorëzimit të ESA (spoc-3-torso-decompositions)
PROBLEM_ID = {"easy": "small-graph", "medium": "medium-graph", "hard": "large-graph"}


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


def anneal_core(g0, order, core, seconds, rnd):
    """SA mbi renditjen e `core` vertekseve të fundit. Prefiksi mbahet fiks."""
    n = len(order)
    p = n - core
    g = list(g0)
    prefix_out = [eliminate_vertex(g, v) for v in order[:p]]   # g tani = grafi i bërthamës
    prefix_max_suffix = widths(prefix_out)

    def total(tail):
        out_t = outdegrees(g, tail)
        return hypervolume_of(prefix_out + out_t)

    tail = order[p:]
    cur = total(tail)
    best, best_tail = cur, tail[:]
    print(f"  fillimi HV={cur}", flush=True)
    start = time.time()
    T0, it = max(5.0, cur * 1e-4), 0
    while True:
        frac = (time.time() - start) / seconds
        if frac >= 1:
            break
        T = T0 * (1 - frac) + 0.01
        i, j = rnd.randrange(core), rnd.randrange(core)
        if i == j:
            continue
        old = tail[:]
        if rnd.random() < 0.5:
            tail[i], tail[j] = tail[j], tail[i]            # swap
        else:
            tail.insert(j, tail.pop(i))                    # insertion
        new = total(tail)
        if new >= cur or rnd.random() < math.exp((new - cur) / T):
            cur = new
            if cur > best:
                best, best_tail = cur, tail[:]
        else:
            tail = old
        it += 1
    print(f"  SA: {it} iteracione, HV={best}", flush=True)
    return order[:p] + best_tail


def pareto_points(out, k=20):
    """k pika jo-të-dominuara (t, w[t]) që maksimizojnë sipërfaqen e dominuar (pika reference zyrtare = (n, n))."""
    n = len(out)
    w = widths(out)
    pts = [(t, w[t]) for t in range(n) if t == 0 or w[t] < w[t - 1]]

    def area(ps):
        return sum((nxt[0] - t) * (n - x)
                   for (t, x), nxt in zip(ps, ps[1:] + [(n, 0)]))

    while len(pts) > k:                    # hiq pikën që e ul më pak sipërfaqen
        i = max(range(len(pts)), key=lambda j: area(pts[:j] + pts[j + 1:]))
        pts.pop(i)
    return pts


def run(name, seconds):
    n, g = load_graph(f"data/{name}.gr")
    rnd = random.Random(0)
    print(f"{name}: n={n}")
    # 1. rinisje të rastësishme të min-degree (20% e kohës)
    best_order, best_hv = None, -1
    t0 = time.time()
    r = 0
    while r == 0 or time.time() - t0 < 0.2 * seconds:
        order = greedy_order(g, rnd, noise=0 if r == 0 else 1.0)
        hv = hypervolume_of(outdegrees(g, order))
        if r == 0:
            print(f"  min-degree HV={hv}", flush=True)
        if hv > best_hv:
            best_order, best_hv = order, hv
        r += 1
    print(f"  {r} rinisje, HV më i mirë={best_hv}", flush=True)
    # 2. Simulated Annealing mbi bërthamën
    order = anneal_core(g, best_order, CORE_SIZE[name], 0.8 * seconds, rnd)
    out = outdegrees(g, order)
    pts = pareto_points(out)
    print("  HV final (1 permutacion):", hypervolume_of(out))
    print("  pikat (t, gjerësia):", pts)
    with open(f"solution_{name}.json", "w") as f:
        json.dump([{"decisionVector": [order + [t] for t, _ in pts], "problem": PROBLEM_ID[name],
                    "challenge": "spoc-3-torso-decompositions"}], f)


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "easy",
        float(sys.argv[2]) if len(sys.argv) > 2 else 60)
