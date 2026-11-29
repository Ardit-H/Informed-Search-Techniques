"""Landscape i problemit të uljes së mysafirëve (instanca e njëjtë me seating_sat.py).

Reprezentimi për analizën: a[g] = tavolina e mysafirit g (100 variabla me domain {0..9}); kjo është
njësoj si variablat x[g][t] të formulës SAT me kushtin "saktësisht një tavolinë për mysafir".
Objektivi f(a) = numri i shkeljeve të kushteve (minimizohet, f=0 <=> formula SAT është e plotësuar):
  - çifte të ndaluara në të njëjtën tavolinë
  - çifte të detyruara në tavolina të ndryshme
  - mysafirë tepër në tavolina (madhësia > 10)
  - për çdo tavolinë max(0, |M - F| - 3)
Fqinjësia: zhvendosja e një mysafiri në një tavolinë tjetër (100 * 9 = 900 fqinjë).
"""
import math
import random

from seating_sat import CAPACITY, MAX_DIFF, N_GUESTS, N_TABLES, make_instance

gender, forbidden, together = make_instance()


def f(a):
    v = sum(a[x] == a[y] for x, y in forbidden) + sum(a[x] != a[y] for x, y in together)
    size = [0] * N_TABLES
    males = [0] * N_TABLES
    for g in range(N_GUESTS):
        size[a[g]] += 1
        males[a[g]] += gender[g] == "M"
    for t in range(N_TABLES):
        v += max(0, size[t] - CAPACITY)
        v += max(0, abs(2 * males[t] - size[t]) - MAX_DIFF)
    return v


def random_state(rnd):
    return [rnd.randrange(N_TABLES) for _ in range(N_GUESTS)]


def descend(a, rnd):
    """First-improvement hill climbing; ndalon kur asnjë zhvendosje nuk e përmirëson f."""
    cur = f(a)
    while cur > 0:
        moves = [(g, t) for g in range(N_GUESTS) for t in range(N_TABLES) if t != a[g]]
        rnd.shuffle(moves)
        for g, t in moves:
            old = a[g]
            a[g] = t
            new = f(a)
            if new < cur:
                cur = new
                break
            a[g] = old
        else:
            return cur            # minimum lokal
    return cur


def main():
    rnd = random.Random(0)
    log10_all = N_GUESTS * math.log10(N_TABLES)
    log10_bal = (math.lgamma(N_GUESTS + 1) - N_TABLES * math.lgamma(CAPACITY + 1)) / math.log(10)
    print(f"Hapësira e kërkimit: 10^{N_GUESTS} = 10^{log10_all:.0f}; vetëm ulje me 10 për tavolinë: "
          f"100!/(10!)^10 ≈ 10^{log10_bal:.1f}")
    print(f"Fqinjë për gjendje: {N_GUESTS * (N_TABLES - 1)}; çifte të ndaluara: {len(forbidden)}, të detyruara: {len(together)}")

    sample = [f(random_state(rnd)) for _ in range(20000)]
    m = sum(sample) / len(sample)
    print(f"f e gjendjeve të rastësishme (20000): mesatarja = {m:.1f}, min = {min(sample)}, max = {max(sample)}")

    # random walk -> autokorrelacioni
    a = random_state(rnd)
    series = []
    for _ in range(20000):
        g = rnd.randrange(N_GUESTS)
        a[g] = rnd.choice([t for t in range(N_TABLES) if t != a[g]])
        series.append(f(a))
    mm = sum(series) / len(series)
    var = sum((x - mm) ** 2 for x in series) / len(series)
    rho1 = sum((series[i] - mm) * (series[i + 1] - mm) for i in range(len(series) - 1)) / (len(series) - 1) / var
    print(f"Random walk: ρ(1) = {rho1:.3f}, gjatësia e korrelacionit = {-1 / math.log(abs(rho1)):.1f}")

    # hill climbing nga fillime të rastësishme
    ends = [descend(random_state(rnd), rnd) for _ in range(30)]
    print(f"Hill climbing nga 30 fillime: f në minimumin lokal -> min {min(ends)}, mesatarja "
          f"{sum(ends) / len(ends):.1f}, max {max(ends)}; arrijnë f=0: {sum(e == 0 for e in ends)}/30")


if __name__ == "__main__":
    main()
