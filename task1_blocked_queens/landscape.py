"""Landscape i Blocked N-Queens (instanca N=8, katrorët e bllokuar (0,0), (1,1), (3,2)).

Reprezentimi për analizën: permutacion p, ku p[r] = kolona e mbretëreshës në rreshtin r
(rreshtat dhe kolonat janë automatikisht të ndryshme -> 8! = 40320 gjendje, numërohen të gjitha).
Objektivi f(p) = çifte mbretëreshash në të njëjtën diagonale + mbretëresha në katror të bllokuar (minimizohet).
Fqinjësia: ndërrimi i kolonave të dy rreshtave (C(8,2) = 28 fqinjë).
"""
import itertools
import math
import random
from collections import Counter


N = 8
BLOCKED = [(0, 0), (1, 1), (3, 2)]


def f(p, blocked):
    conflicts = sum(1 for r in range(N) if (r, p[r]) in blocked)
    for r1 in range(N):
        for r2 in range(r1 + 1, N):
            if abs(p[r1] - p[r2]) == r2 - r1:
                conflicts += 1
    return conflicts


def neighbors(p):
    for i, j in itertools.combinations(range(N), 2):
        q = list(p)
        q[i], q[j] = q[j], q[i]
        yield tuple(q)


def hill_climb(start, fit, rnd):
    """Steepest descent me tie-break të rastësishëm; ndalon në minimum lokal."""
    cur = start
    while True:
        best_val, best = fit[cur], []
        for q in neighbors(cur):
            if fit[q] < best_val:
                best_val, best = fit[q], [q]
            elif fit[q] == best_val and best:
                best.append(q)
        if not best:
            return cur
        cur = rnd.choice(best)


def main():
    blocked = set(BLOCKED)
    states = list(itertools.permutations(range(N)))
    fit = {p: f(p, blocked) for p in states}

    print(f"Hapësira e kërkimit: N^N = {N ** N} (përgjithësisht), si permutacione: {len(states)}")
    dist = Counter(fit.values())
    print("Shpërndarja e f (vlera: numri i gjendjeve):", dict(sorted(dist.items())))
    solutions = [p for p in states if fit[p] == 0]
    print(f"Zgjidhje (f=0): {len(solutions)}  ({100 * len(solutions) / len(states):.2f}% e gjendjeve)")
    mean = sum(fit.values()) / len(fit)
    print(f"f mesatare = {mean:.2f}, min = {min(fit.values())}, max = {max(fit.values())}")

    # minimume lokale: asnjë fqinj nuk është strikt më i mirë
    local_min = [p for p in states if all(fit[q] >= fit[p] for q in neighbors(p))]
    strict = [p for p in local_min if all(fit[q] > fit[p] for q in neighbors(p))]
    non_global = [p for p in local_min if fit[p] > 0]
    print(f"Minimume lokale (jo-strikte): {len(local_min)}, strikte: {len(strict)}, "
          f"jo-globale (f>0): {len(non_global)}")
    print("Vlerat e f te minimumet lokale jo-globale:", dict(sorted(Counter(fit[p] for p in non_global).items())))

    # neutraliteti: pjesa e fqinjëve me të njëjtën f
    same = total = 0
    for p in states:
        for q in neighbors(p):
            total += 1
            same += fit[q] == fit[p]
    print(f"Neutraliteti (fqinjë me të njëjtën f): {100 * same / total:.1f}%")

    # random walk -> autokorrelacioni
    rnd = random.Random(0)
    p = rnd.choice(states)
    series = []
    for _ in range(20000):
        p = rnd.choice(list(neighbors(p)))
        series.append(fit[p])
    m = sum(series) / len(series)
    var = sum((x - m) ** 2 for x in series) / len(series)
    rho1 = sum((series[i] - m) * (series[i + 1] - m) for i in range(len(series) - 1)) / (len(series) - 1) / var
    print(f"Random walk: autokorrelacioni ρ(1) = {rho1:.3f}, gjatësia e korrelacionit = {-1 / math.log(abs(rho1)):.2f}")

    # hill climbing nga fillime të rastësishme
    runs, ok = 2000, 0
    for _ in range(runs):
        ok += fit[hill_climb(rnd.choice(states), fit, rnd)] == 0
    print(f"Hill climbing nga {runs} fillime të rastësishme: {100 * ok / runs:.1f}% arrijnë zgjidhje (f=0)")


if __name__ == "__main__":
    main()
