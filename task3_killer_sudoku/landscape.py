"""Landscape i Killer Sudoku (puzzle i njëjtë me killer_sudoku.py).

Reprezentimi për analizën: grid 9x9 ku çdo rresht është permutacion i 1..9 (kufizimi i rreshtave plotësohet
gjithmonë) -> (9!)^9 gjendje.
Objektivi f(x) = shkeljet e mbetura (minimizohet, f=0 <=> zgjidhje):
  - për çdo kafaz: |shuma - shuma e kërkuar| + (madhësia e kafazit - numri i vlerave të ndryshme)
  - për çdo kolonë dhe bllok 3x3: 9 - numri i vlerave të ndryshme
Fqinjësia: ndërrimi i dy qelizave në të njëjtin rresht (9 * C(9,2) = 324 fqinjë).
"""
import math
import random

from killer_sudoku import CAGES, solve


def f(g):
    v = 0
    for total, cells in CAGES:
        vals = [g[r][c] for r, c in cells]
        v += abs(sum(vals) - total) + len(vals) - len(set(vals))
    for c in range(9):
        v += 9 - len({g[r][c] for r in range(9)})
    for br in range(3):
        for bc in range(3):
            v += 9 - len({g[3 * br + i][3 * bc + j] for i in range(3) for j in range(3)})
    return v


def random_grid(rnd):
    return [rnd.sample(range(1, 10), 9) for _ in range(9)]


def descend(g, rnd):
    """First-improvement hill climbing me ndërrime brenda rreshtit."""
    cur = f(g)
    while cur > 0:
        moves = [(r, c1, c2) for r in range(9) for c1 in range(9) for c2 in range(c1 + 1, 9)]
        rnd.shuffle(moves)
        for r, c1, c2 in moves:
            g[r][c1], g[r][c2] = g[r][c2], g[r][c1]
            new = f(g)
            if new < cur:
                cur = new
                break
            g[r][c1], g[r][c2] = g[r][c2], g[r][c1]
        else:
            return cur
    return cur


def main():
    rnd = random.Random(0)
    print(f"Hapësira e kërkimit: (9!)^9 ≈ 10^{9 * math.log10(math.factorial(9)):.1f}; "
          f"me 81 variabla në 1..9 pa kufizime: 9^81 ≈ 10^{81 * math.log10(9):.1f}")
    print(f"Fqinjë për gjendje: {9 * 36}; kafaze: {len(CAGES)}")
    print(f"Zgjidhje të sakta (CP-SAT): {len(solve(CAGES))} (kërkuam max 2)")

    sample = [f(random_grid(rnd)) for _ in range(20000)]
    m = sum(sample) / len(sample)
    print(f"f e gjendjeve të rastësishme (20000): mesatarja = {m:.1f}, min = {min(sample)}, max = {max(sample)}")

    g = random_grid(rnd)
    series = []
    for _ in range(20000):
        r = rnd.randrange(9)
        c1, c2 = rnd.sample(range(9), 2)
        g[r][c1], g[r][c2] = g[r][c2], g[r][c1]
        series.append(f(g))
    mm = sum(series) / len(series)
    var = sum((x - mm) ** 2 for x in series) / len(series)
    rho1 = sum((series[i] - mm) * (series[i + 1] - mm) for i in range(len(series) - 1)) / (len(series) - 1) / var
    print(f"Random walk: ρ(1) = {rho1:.3f}, gjatësia e korrelacionit = {-1 / math.log(abs(rho1)):.1f}")

    ends = [descend(random_grid(rnd), rnd) for _ in range(30)]
    print(f"Hill climbing nga 30 fillime: f në minimumin lokal -> min {min(ends)}, mesatarja "
          f"{sum(ends) / len(ends):.1f}, max {max(ends)}; arrijnë f=0: {sum(e == 0 for e in ends)}/30")


if __name__ == "__main__":
    main()
