"""Verifikim i zgjidhjeve me logjikën e UDP zyrtar të SpOC-3 (graph_torso_udp).

Është port i drejtpërdrejtë i `_perm2fitness`, `fitness` dhe `combine_scores` nga kodi zyrtar
(https://api.optimize.esa.int/media/problems/spoc-3-torso-decompositions-small-graph-1711380312223.py),
por me numpy në vend të torch dhe me hypervolume 2D të llogaritur direkt (pa pygmo).
Fitness = [gjerësia e torsos, t], të dyja minimizohen; pika reference = (n, n).
Përdorimi: python verify_torso.py <easy|medium|hard|selftest>
"""
import json
import sys

import numpy as np

MAX_TW = 500


def load(path):
    e = np.loadtxt(path, dtype=np.int32)
    n = int(e.max()) + 1
    g = np.zeros((n, n), dtype=bool)
    g[e[:, 0], e[:, 1]] = True
    g[e[:, 1], e[:, 0]] = True
    return n, g


def fitness(graph, n, x):
    x = np.array(x, dtype=np.int32)
    perm, t = x[:-1], int(x[-1])
    assert len(x) == n + 1 and x.min() >= 0 and x.max() <= n - 1
    if len(set(perm)) != len(perm):
        return [MAX_TW + 1, n]
    torso = graph.copy()
    max_degree = 0
    for step, v in enumerate(perm):
        nz = np.where(torso[v])[0]
        degree = len(nz)
        if step >= t and degree > max_degree:
            max_degree = degree
        if degree > MAX_TW:
            max_degree = MAX_TW + 1
            break
        torso[np.ix_(nz, nz)] = True                 # lidh të gjithë fqinjët e v
        torso[nz, nz] = False                        # pa laqe (self-loops)
        torso[v, nz] = False
        torso[nz, v] = False
    return [max_degree, t]


def hypervolume_2d(points, ref):
    """HV (minimizim) i pikave 2D ndaj pikës reference ref."""
    pts = sorted(set(map(tuple, points)))
    hv, best_y = 0, ref[1]
    for x, y in pts:
        if y < best_y:
            hv += (ref[0] - x) * (best_y - y)
            best_y = y
    return hv


def combine_scores(points, n):
    """Njësoj si `combine_scores` zyrtar: -hypervolume me referencë (n, n).
    Përdor pygmo nëse është i instaluar, përndryshe hypervolume_2d (llogaritje ekuivalente)."""
    if len(points) == 0:
        return 0.0
    try:
        import pygmo as pg
        return -pg.hypervolume(np.array(points, dtype=float)).compute(np.array([n, n]))
    except ImportError:
        return -float(hypervolume_2d(points, (n, n)))


def selftest():
    # 1. Shembulli nga README: graf me 10 nyje, x=[0,1,2,4,5,3,6,8,9,7,6] -> torso madhësi 4, gjerësi 2
    edges = [(0, 1), (0, 2), (1, 6), (2, 8), (3, 8), (3, 9), (4, 5), (4, 6), (4, 7)]
    g = np.zeros((10, 10), dtype=bool)
    for u, v in edges:
        g[u, v] = g[v, u] = True
    f = fitness(g, 10, [0, 1, 2, 4, 5, 3, 6, 8, 9, 7, 6])
    assert f == [2, 6], f
    # 2. hypervolume_2d kundrejt llogaritjes me forcë brute (numërim i qelizave të dominuara)
    rng = np.random.default_rng(0)
    for _ in range(200):
        n = 30
        pts = [tuple(rng.integers(0, n, 2)) for _ in range(rng.integers(1, 8))]
        brute = sum(any(x <= i and y <= j for x, y in pts) for i in range(n) for j in range(n))
        assert hypervolume_2d(pts, (n, n)) == brute
    print("selftest OK (shembulli i README + HV 2D kundrejt forcës brute)")


if __name__ == "__main__":
    if sys.argv[1] == "selftest":
        selftest()
        sys.exit()
    name = sys.argv[1]
    n, g = load(f"data/{name}.gr")
    sol = json.load(open(f"solution_{name}.json"))[0]["decisionVector"]
    pts = [fitness(g, n, x) for x in sol]
    print(f"{name}: n={n}, {len(sol)} vektorë")
    print("fitness [gjerësia, t]:", pts)
    print("Score (combine_scores = -HV, ref=(n,n)):", combine_scores(pts, n))
