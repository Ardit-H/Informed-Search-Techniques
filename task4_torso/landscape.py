"""Landscape i Torso Decompositions (të njëjtat funksione si torso_sa.py).

Reprezentimi: permutacion p i n vertekseve + prag t. Për një permutacion fiksojmë cilësinë
  HV(p) = sum_t (501 - w(t))   (maksimizohet; w(t) = gjerësia e torsos që fillon në t)
Fqinjësia: swap i dy pozicioneve në distancë <= 30 (njësoj si në SA).
Landscape matet rreth zgjidhjes min-degree dhe përmes një random walk të pranuar gjithmonë.
Përdorimi: python landscape.py <easy|medium> <numri i mostrave>
"""
import math
import random
import sys
import time

from torso_sa import greedy_order, hypervolume_of, load_graph, outdegrees

WINDOW = 30


def swap_neighbor(order, rnd):
    n = len(order)
    while True:
        i = rnd.randrange(n)
        j = min(n - 1, max(0, i + rnd.randint(-WINDOW, WINDOW)))
        if i != j:
            q = order[:]
            q[i], q[j] = q[j], q[i]
            return q


def main(name, samples):
    rnd = random.Random(0)
    n, g = load_graph(f"data/{name}.gr")
    print(f"{name}: n={n}")
    print(f"Hapësira e kërkimit: n! permutacione ≈ 10^{math.lgamma(n + 1) / math.log(10):.0f}, "
          f"çdo permutacion me n pragje t; fqinjë me swap në dritare: ~{n * 2 * WINDOW // 2}")

    t0 = time.time()
    base = greedy_order(g, rnd, noise=0)
    hv0 = hypervolume_of(outdegrees(g, base))
    print(f"HV(min-degree) = {hv0}  (koha e një vlerësimi ~{time.time() - t0:.2f}s)")

    perm = list(range(n))
    rnd.shuffle(perm)
    print(f"HV(permutacion i rastësishëm) = {hypervolume_of(outdegrees(g, perm))}")

    # fqinjët e min-degree
    better = equal = worse = 0
    deltas = []
    for _ in range(samples):
        d = hypervolume_of(outdegrees(g, swap_neighbor(base, rnd))) - hv0
        deltas.append(d)
        better += d > 0
        equal += d == 0
        worse += d < 0
    s = len(deltas)
    print(f"{s} fqinjë të mostruar: më të mirë {100 * better / s:.1f}%, të barabartë (plateau) "
          f"{100 * equal / s:.1f}%, më të këqij {100 * worse / s:.1f}%")
    print(f"Ndryshimi i HV: min {min(deltas)}, mesatarja {sum(deltas) / s:.1f}, max {max(deltas)}")

    # random walk (pranohet çdo swap) nga min-degree -> autokorrelacioni
    cur, series = base, []
    for _ in range(samples):
        cur = swap_neighbor(cur, rnd)
        series.append(hypervolume_of(outdegrees(g, cur)))
    m = sum(series) / s
    var = sum((x - m) ** 2 for x in series) / s
    changes = sum(series[i] != series[i + 1] for i in range(s - 1))
    print(f"Random walk ({s} hapa): HV nga {min(series)} në {max(series)}, "
          f"HV ndryshon në {changes} hapa nga {s - 1}")
    if var > 0:
        rho1 = sum((series[i] - m) * (series[i + 1] - m) for i in range(s - 1)) / (s - 1) / var
        print(f"ρ(1) = {rho1:.3f}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "easy",
         int(sys.argv[2]) if len(sys.argv) > 2 else 200)
