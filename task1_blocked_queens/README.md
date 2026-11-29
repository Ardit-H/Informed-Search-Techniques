# Detyra 1: Blocked N-Queens (A*)

Skedarët: `blocked_queens.py` (A* dhe heuristikat), `landscape.py` (analiza e landscape).

## 1. Modelimi i problemit
Në tabelën `N x N` vendosen `N` mbretëresha ashtu që asnjëra të mos sulmojë tjetrën (rresht, kolonë, diagonale)
dhe asnjë mbretëreshë të mos qëndrojë në katror të bllokuar. Katrorët e bllokuar vetëm ndalojnë vendosjen,
nuk ndalojnë sulmet. Është problem CSP, i zgjidhur këtu si kërkim në hapësirën e gjendjeve me A*.

## 2. Reprezentimi
**Variabla:** `Q_r` = kolona e mbretëreshës në rreshtin `r`, për `r = 0..N-1` (një mbretëreshë për rresht,
sepse duhen `N` mbretëresha dhe dy në të njëjtin rresht do të sulmonin njëra-tjetrën).

**Domain:** `D_r = { c : (r, c) nuk është i bllokuar }`.

**Kufizime:** `Q_i != Q_j` (kolona të ndryshme) dhe `|Q_i - Q_j| != |i - j|` (diagonale të ndryshme).

**Gjendja në A\*:** tuple me kolonat e mbretëreshave të vendosura rresht pas rreshti, `(Q_0, ..., Q_{k-1})`.
Veprimi vendos mbretëreshën e rreshtit `k` në një kolonë të sigurt; kostoja e hapit është 1; gjendja
përfundimtare ka gjatësi `N`.

## 3. Funksioni objektiv
- **A\*:** `f(s) = g(s) + h(s)`, ku `g(s) = k` (numri i mbretëreshave të vendosura). Çdo zgjidhje ka kosto `N`.
- `h1(s) = N - k` (admissible).
- `h2(s) = N - k`, por `INF` nëse një rresht i mbetur nuk ka asnjë katror të sigurt (admissible; dominon `h1`).
- `h3(s) = 2 (N - k)` (+ `INF` për rreshta të vdekur); nuk është admissible.
- **Landscape (kërkim lokal):** `f(p)` = numri i çifteve në të njëjtën diagonale + numri i mbretëreshave në katror
  të bllokuar; minimizohet, `f(p) = 0` është zgjidhje.

Numri i nyjeve të zgjeruara nga A\*:

| Instanca | h1 | h2 | h3 |
|---|---|---|---|
| N=8, 3 të bllokuara | 22 | 16 | 16 |
| N=8, 10 të bllokuara | 98 | 45 | 45 |
| N=12, 20 të bllokuara | 681 | 242 | 242 |
| N=16, 30 të bllokuara | 2293 | 921 | 921 |

`h2` zgjeron rreth 2.5 herë më pak nyje se `h1` dhe gjen zgjidhje optimale, ndaj është heuristika admissible e propozuar.
`h3` jep të njëjtin numër nyjesh sepse të gjitha zgjidhjet kanë të njëjtën thellësi.

## 4. Landscape
Ekzekutimi: `python landscape.py`. Instanca: `N=8`, katrorët e bllokuar `(0,0)`, `(1,1)`, `(3,2)`.
Gjendja është permutacion `p` (`p[r]` = kolona e rreshtit `r`), fqinjësia është ndërrimi i kolonave të dy rreshtave
(`C(8,2) = 28` fqinjë). Numërohen të gjitha `8! = 40320` gjendjet.

| Madhësia | Vlera |
|---|---|
| Hapësira e kërkimit | `N^N = 16 777 216`; si permutacione `8! = 40 320` |
| Zgjidhje (`f = 0`) | 65 (0.16%), përputhet me numërimin nga modeli i A\* |
| `f` mesatare / min / max | 5.38 / 0 / 30 |
| Minimume lokale | 782 (70 strikte); 717 jo-globale me `f` = 1 (437), 2 (260), 3 (20) |
| Neutraliteti (fqinjë me të njëjtën `f`) | 17.0% |
| Random walk: `ρ(1)` / gjatësia e korrelacionit | 0.523 / 1.54 |
| Hill climbing nga 2000 fillime të rastësishme | 38.2% arrijnë zgjidhje |

Shpërndarja e `f` (vlera: numri i gjendjeve): `0: 65, 1: 651, 2: 2237, 3: 5509, 4: 7375, 5: 7489, 6: 6330, 7: 4097, 8: 2893, 9: 1572, 10: 831, ...`.

**Interpretimi:** landscape-i është mesatarisht i vrazhdë (`ρ(1) ≈ 0.5`, gjatësia e korrelacionit ≈ 1.5) me shumë
minimume lokale afër optimumit (`f` = 1 ose 2); kërkimi lokal i thjeshtë bie në minimum lokal në rreth 62% të rasteve.
Prandaj A\* me kontroll përpara (`h2`) është më i përshtatshëm: kontrollon zgjidhshmërinë para se të zgjerojë.
