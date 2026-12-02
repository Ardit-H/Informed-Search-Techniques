# Detyra 3: Killer Sudoku (CSP)

Skedarët: `killer_sudoku.py` (modeli CP-SAT), `landscape.py` (analiza e landscape).

## 1. Modelimi i problemit
Killer Sudoku: grid `9 x 9` ku çdo rresht, kolonë dhe bllok `3 x 3` përmban shifrat 1..9 pa përsëritje, dhe grid-i është
ndarë në kafaze; shifrat brenda një kafazi janë të ndryshme dhe shuma e tyre është numri i dhënë i kafazit.
Puzzle-n e kemi gjeneruar nga një grid i zgjidhur (31 kafaze) dhe zgjidhet me Constraint Programming (OR-Tools CP-SAT).

## 2. Reprezentimi
**Variabla:** `x[r][c]` për `r, c = 0..8` (81 variabla).

**Domain:** `{1, ..., 9}`.

**Kufizime:**
- `AllDifferent` për secilin nga 9 rreshtat, 9 kolonat dhe 9 blloqet `3 x 3`;
- për secilin kafaz `k`: `AllDifferent(x[r][c] : (r,c) ∈ k)` dhe `sum_{(r,c) ∈ k} x[r][c] = total_k`.

## 3. Funksioni objektiv
Është problem plotësimi kufizimesh (CSP), jo optimizimi: nuk ka funksion objektiv, kërkohet çdo caktim që i plotëson
të gjitha kufizimet. Për analizën e landscape përdorim numrin e shkeljeve:

`f(x)` = `sum_k ( |shuma_k - total_k| + (madhësia_k - numri i vlerave të ndryshme në k) )`
+ `sum_{kolona} (9 - vlera të ndryshme)` + `sum_{blloqe} (9 - vlera të ndryshme)`.
Minimizohet, `f = 0` <=> zgjidhje. Rreshtat mbahen si permutacione të 1..9, ndaj plotësohen gjithmonë.

## 4. Landscape
Ekzekutimi: `python landscape.py`. Fqinjësia: ndërrimi i dy qelizave në të njëjtin rresht (`9 * C(9,2) = 324` fqinjë).

| Madhësia | Vlera |
|---|---|
| Hapësira naive | `9^81 ≈ 1.97·10^77` (81 qeliza, pa kufizime) |
| Me rreshtat si permutacione | `(9!)^9 ≈ 1.1·10^50` (përfaqësimi i kërkimit lokal) |
| Zgjidhje | 1 (CP-SAT, kërkuam deri në 2) |
| `f` e gjendjeve të rastësishme (20 000) | mesatare 195.5, min 122, max 270 |
| Random walk: `ρ(1)` / gjatësia e korrelacionit | 0.958 / 23.2 |
| Hill climbing nga 30 fillime | minimume lokale me `f` nga 32 në 60 (mesatarja 43.6); 0/30 arrijnë `f = 0` |

**Interpretimi:** një zgjidhje e vetme në `10^50` gjendje, me landscape të lëmuar por me minimume lokale të thella
(`f ≈ 44`): kërkimi lokal nuk e gjen zgjidhjen. CP-SAT e zgjidh sepse përhap kufizimet dhe pret degët e pamundura
(`AllDifferent` dhe shumat e kafazeve zvogëlojnë domain-et para se të bëhet kërkimi).
