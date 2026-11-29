# Informed Search Techniques, SAT, CSP, Local Search (Detyra 2 - AI)

Zgjidhje në Python për katër probleme: kërkim i informuar (A\*), SAT, CSP dhe metaheuristika.

Instalimi: `pip install -r requirements.txt`

| Detyra | Skedari | Ekzekutimi |
|---|---|---|
| 1. Blocked N-Queens (A*, 3 heuristika) | `task1_blocked_queens/blocked_queens.py` | `python task1_blocked_queens/blocked_queens.py` |
| 2. SAT - uljet e mysafirëve | `task2_sat/seating_sat.py` | `python task2_sat/seating_sat.py` |
| 3. Killer Sudoku (CSP, CP-SAT) | `task3_killer_sudoku/killer_sudoku.py` | `python task3_killer_sudoku/killer_sudoku.py` |
| 4. Torso Decompositions (metaheuristikë) | `task4_torso/torso_sa.py` | `cd task4_torso && python torso_sa.py easy` |

Çdo detyrë ka një `README.md` në dosjen e vet me: modelimin e problemit, reprezentimin (variabla, domain),
funksionin objektiv dhe llogaritjen e landscape (`landscape.py` në secilën dosje).

| Detyra | Dokumentacioni i detajuar |
|---|---|
| 1 | [task1_blocked_queens/README.md](task1_blocked_queens/README.md) |
| 2 | [task2_sat/README.md](task2_sat/README.md) |
| 3 | [task3_killer_sudoku/README.md](task3_killer_sudoku/README.md) |
| 4 | [task4_torso/README.md](task4_torso/README.md) |

## 1. Blocked N-Queens
Vendosen N mbretëresha në tabelën NxN ashtu që asnjëra të mos sulmojë tjetrën (rresht, kolonë, diagonale)
dhe asnjë mbretëreshë të mos qëndrojë në katror të bllokuar. Katrorët e bllokuar vetëm ndalojnë vendosjen,
nuk ndalojnë sulmet.

A\*: gjendja = kolonat e mbretëreshave të vendosura rresht pas rreshti, kosto 1 për mbretëreshë.
- `h1` = N-k (admissible)
- `h2` = N-k, por INF nëse një rresht i mbetur nuk ka katror të sigurt (admissible, dominon h1)
- `h3` = 2(N-k) + INF për rreshta të vdekur (jo admissible)

Nga rezultatet (nyje të zgjeruara), `h2` zgjeron ~2.5x më pak nyje se `h1` dhe gjen zgjidhje optimale,
ndaj propozohet si heuristika admissible. `h3` jep të njëjtin numër nyjesh sepse zgjidhja ka thellësi fikse.

## 2. SAT
Variabla `x[g][t]` (mysafiri g ulet në tavolinën t); klauzola: (1) çdo mysafir të paktën një tavolinë,
(2) më së shumti një, (3) tavolina ≤ 10, (4) çiftet e ndaluara `¬x[a][t] ∨ ¬x[b][t]`, (5) çiftet e detyruara
(ekuivalencë), (6) gjinia: |M−F| ≤ 3 me 10 vende ⇔ 4 ≤ M ≤ 6 (kardinalitet me sequential counter).
Instanca (gjinitë, çiftet e ndaluara dhe të detyruara) gjenerohet me seed fiks. Gjeneron `seating.cnf`
(DIMACS) dhe e zgjidh me Glucose3; zgjidhja verifikohet në kod.

## 3. Killer Sudoku
CP-SAT: `AllDifferent` për rreshta/kolona/blloqe/kafaze + shuma e kafazit. Puzzle (31 kafaze) është gjeneruar
nga ne nga një grid i zgjidhur dhe ka zgjidhje unike (kontrollohet duke kërkuar 2 zgjidhje).

## 4. Torso Decompositions
Të dhënat nga [esa/SpOC3](https://github.com/esa/SpOC3) (`task4_torso/data`). Vektori i vendimit është një
permutacion i vertekseve plus pragu `t`; torso = `n-t` vertekset e fundit, gjerësia = outdegree maksimal
në grafin e mbushur (fill-in). Cilësia e një permutacioni: `HV = sum_t (501 - w(t))`, ku `w(t)` është
gjerësia e torsos që fillon në `t`.

**v1 (baseline):** eliminim lakmitar min-degree. HV: easy 652927 (gjerësia 20), medium 342939 (gjerësia 285).

**v2:** Simulated Annealing mbi gjithë permutacionin (swap i dy vertekseve afër njëri-tjetrit), me zgjidhje
fillestare min-degree. Rezultat: easy 652927 -> 652931, medium nuk përmirësohet (vetëm ~45 iteracione në 60 s,
sepse çdo vlerësim me `set` është i ngadaltë). Përfundim: duhet vlerësim shumë më i shpejtë.

**v3:** grafi si bitset (një `int` për vertex) -> vlerësimi është shumë më i shpejtë (hard.gr: ~11 s -> ~0.6 s),
dhe rinisje të rastësishme të min-degree (zhurmë në tie-break), mbahet më e mira. Shtohet `hard.gr`.
HV: easy 652927, medium 363144 (+6%), hard 129602. Eksperimentuam edhe me min-fill: përmirësim i vogël
(medium 350758) dhe shumë i ngadaltë (~36 s), ndaj e refuzuam.

**v4 (final):** pjesa e dendur ("bërthama", vertekset e fundit) ku ndodh gjerësia maksimale optimizohet me
Simulated Annealing (swap/insertion) mbi rendin e saj, ndërsa prefiksi mbahet fiks; vlerësimi është i shpejtë
falë bitset-eve. Nga permutacioni më i mirë zgjidhen 20 pika jo-të-dominuara (t, gjerësi) që maksimizojnë
sipërfaqen e dominuar me pikë reference zyrtare `(n, n)`. Dalja: `solution_<graf>.json` me 20 vektorë vendimi.

Ekzekutimi: `cd task4_torso && python torso_sa.py <easy|medium|hard> <sekonda>`

| Graf | HV min-degree (v1) | HV pas v4 (1 permutacion) |
|---|---|---|
| easy | 652927 | 653398 |
| medium | 342939 | 363149 |
| hard | 129602 | 134012 |

**Verifikimi:** zgjidhjet vlerësohen me kodin zyrtar të ESA (`task4_torso/official/`, i pandryshuar): `cd task4_torso && python official_check.py <easy|medium|hard>` (kërkon torch, pygmo, loguru dhe matplotlib; shih `task4_torso/README.md` për instalimin me conda). Score-et zyrtare: easy -1,814,989 · medium -1,617,655 · hard -4,797,444.
