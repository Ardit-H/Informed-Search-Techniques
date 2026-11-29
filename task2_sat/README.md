# Detyra 2: SAT, uljet e mysafirëve

Skedarët: `seating_sat.py` (formula CNF dhe zgjidhja), `landscape.py` (analiza e landscape).

## 1. Modelimi i problemit
100 mysafirë ulen në 10 tavolina me 10 karrige. Kushtet:
- çiftet e ndaluara nuk ulen në të njëjtën tavolinë (60 çifte në instancën tonë);
- çiftet e detyruara ulen në të njëjtën tavolinë (15 çifte);
- në çdo tavolinë `|M - F| <= 3` (M = meshkuj, F = femra).

Detyra kërkon formulën SAT. Instanca (gjinitë dhe çiftet) gjenerohet me seed fiks nga një ulje e fshehur, ndaj ka zgjidhje.

## 2. Reprezentimi
**Variabla:** `x[g][t]`, `g = 0..99`, `t = 0..9` (1000 variabla). `x[g][t] = 1` nëse mysafiri `g` ulet në tavolinën `t`.

**Domain:** `{0, 1}` për secilën.

**Klauzolat (CNF):**
1. çdo mysafir ulet të paktën në një tavolinë: `x[g][0] v ... v x[g][9]`;
2. më së shumti në një: `-x[g][t] v -x[g][u]` për `t < u`;
3. kapaciteti: më së shumti 10 mysafirë për tavolinë (kardinalitet, sequential counter);
4. çifti i ndaluar `(a, b)`: `-x[a][t] v -x[b][t]` për çdo `t`;
5. çifti i detyruar `(a, b)`: `(-x[a][t] v x[b][t])` dhe `(x[a][t] v -x[b][t])` për çdo `t`;
6. gjinia: me 10 vende, `|M - F| <= 3` është njësoj si `4 <= M <= 6`, pra më së shumti 6 meshkuj dhe më së shumti 6 femra për tavolinë (sequential counter).

Formula e plotë ka 15 280 variabla (me ato ndihmëse të sequential counter) dhe 35 620 klauzola. Shkruhet në `seating.cnf` (DIMACS) dhe zgjidhet me Glucose3.

## 3. Funksioni objektiv
Është problem vendimi: gjej caktim që plotëson formulën. Për analizën e landscape përdorim numrin e shkeljeve
(`MaxSAT` / kërkim lokal), mbi përfaqësimin kompakt `a[g] ∈ {0..9}` (tavolina e mysafirit `g`, e barabartë me `x[g][t]`):

`f(a)` = çifte të ndaluara në të njëjtën tavolinë + çifte të detyruara në tavolina të ndryshme
+ mysafirë tepër mbi 10 për tavolinë + `sum_t max(0, |M_t - F_t| - 3)`. Minimizohet, `f = 0` <=> formula plotësohet.

## 4. Landscape
Ekzekutimi: `python landscape.py`. Fqinjësia: zhvendosja e një mysafiri në një tavolinë tjetër (`100 * 9 = 900` fqinjë).

| Madhësia | Vlera |
|---|---|
| Hapësira e kërkimit | `10^100` caktime; me 10 për tavolinë `100! / (10!)^10 ≈ 10^92.4` |
| `f` e gjendjeve të rastësishme (20 000) | mesatare 36.3, min 19, max 63 |
| Random walk: `ρ(1)` / gjatësia e korrelacionit | 0.971 / 34.2 |
| Hill climbing nga 30 fillime | minimume lokale me `f` nga 6 në 15 (mesatarja 10.9); 0/30 arrijnë `f = 0` |

**Interpretimi:** landscape-i është i lëmuar lokalisht (`ρ(1) = 0.97`), por shumë i vështirë globalisht: kapaciteti
i saktë (10 për tavolinë) dhe gjinia bëjnë që çdo zhvendosje e vetme të shkelë një kusht tjetër, ndaj kërkimi lokal
mbetet në minimume lokale larg zgjidhjes. Zgjidhësi SAT (CDCL) e zgjidh formulën menjëherë me mësim klauzolash,
prandaj SAT është mënyra e duhur për këtë problem.
