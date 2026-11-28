"""Torso Decompositions (SpOC-3) - v1: baseline me eliminim 'min-degree'.

Vektori i vendimit: permutacion p[0..n-1] + pragu t. Torso = n-t vertekset e fundit.
Gjerësia e torsos = outdegree maksimal i vertekseve të torsos në grafin e mbushur
(fill-in nga eliminimi, njësoj si në përshkrimin e problemit).

Për një permutacion, gjerësia për prag t është  w(t) = max(outdeg[t..n-1]).
Cilësia e permutacionit = hypervolume me pikë reference (n, 501):
    HV = sum_t (501 - w(t))
Baseline: eliminim lakmitar 'min-degree' (zgjidhet gjithmonë vertexi me shkallën më të vogël).
Përdorimi:  python torso_sa.py <easy|medium> 
"""
import json
import sys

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


def pareto_points(w):
    """Pikat jo-të-dominuara (t, w[t]): për çdo vlerë të w mbahet t më i vogli."""
    return [(t, w[t]) for t in range(len(w)) if t == 0 or w[t] < w[t - 1]]


def run(name):
    n, adj = load_graph(f"data/{name}.gr")
    print(f"{name}: n={n}")
    perm = min_degree_order(adj)
    w = widths(outdegrees(adj, perm))
    print(f"  min-degree HV={hypervolume_of(w)}, gjerësia në t=0: {w[0]}")
    pts = pareto_points(w)
    print(f"  {len(pts)} pika jo-të-dominuara, e para: {pts[0]}, e fundit: {pts[-1]}")
    # Maksimumi 20 vektorë: marrim 20 pikat e para nga fundi (gjerësi më të vogla)
    pts = pts[:1] + pts[-19:]
    with open(f"solution_{name}.json", "w") as f:
        json.dump([{"decisionVector": [perm + [t] for t, _ in pts], "problem": name,
                    "challenge": "spoc-3-torso-decompositions"}], f)


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "easy")
