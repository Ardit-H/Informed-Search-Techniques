# Detyra 4: Torso Decompositions (metaheuristikë)

Skedarët: `torso_sa.py` (algoritmi), `official/` dhe `official_check.py` (kodi zyrtar i vlerësimit të ESA dhe ekzekutimi i tij), `landscape.py`
(analiza e landscape), `data/` (grafet easy, medium, hard nga [esa/SpOC3](https://github.com/esa/SpOC3)).

## 1. Modelimi i problemit
Dhënë graf i padrejtuar `G` me `n` nyje. Një permutacion i nyjeve orienton skajet (nga nyja që vjen e para te e dyta)
dhe e eliminon grafin: kur eliminohet `u`, çdo dy fqinjë të mbetur të tij lidhen me skaj të ri (fill-in).
**Torso** janë `n - t` nyjet e fundit të permutacionit; **gjerësia** e torsos është outdegree maksimal i këtyre nyjeve
(me skajet e reja). Dy objektiva: torso sa më i madh (`t` sa më i vogël) dhe gjerësi sa më e vogël. Qëllimi është një
front i Paretos me deri në 20 zgjidhje, i vlerësuar me hypervolume.

## 2. Reprezentimi
**Variabla:** vektori `x = [p_1, ..., p_n, t]` me `n + 1` numra të plotë.

**Domain:** `p` është permutacion i `{0, ..., n-1}` (`p_i != p_j`), `t ∈ {0, ..., n-1}`.

Brenda programit grafi mbahet si bitset (një `int` për nyje) dhe eliminimi llogaritet me operacione bit.

## 3. Funksioni objektiv
Dy objektiva, që të dyja minimizohen:
- `f1(x) = max_{step >= t} outdeg(p_step)` në grafin e mbushur (nëse ndonjë outdegree tejkalon 500, `f1 = 501`);
- `f2(x) = t`.

Cilësia e një grupi zgjidhjesh është hypervolume me pikë reference `(n, n)`; score-i zyrtar është `-HV`.
Për një permutacion me gjerësi `w(t) = max(outdeg[t..n-1])`, pikat `(w(t), t)` japin
`HV = sum_t (n - w(t))`; ky është objektivi skalar që maksimizon algoritmi (me referencë 501 brenda SA, ekuivalent
sa i përket renditjes së permutacioneve). Nga permutacioni më i mirë zgjidhen 20 pika jo-të-dominuara.

Rezultatet (score zyrtar, `-HV`): easy `-1,814,989`, medium `-1,617,655`, hard `-4,797,444`. Janë llogaritur duke
ekzekutuar pa ndryshime kodin zyrtar të vlerësimit të ESA, i vendosur te `official/` (shih `official/README.md`):
`python official_check.py <easy|medium|hard>` (kërkon torch, loguru, matplotlib dhe pygmo).
`pygmo` nuk instalohet me `pip` në Windows; mjedisi krijohet me conda/micromamba:
`conda create -n torso -c conda-forge python=3.11 pygmo pytorch-cpu loguru matplotlib-base numpy`
Skedarët `solution_*.json` janë në formatin e dorëzimit të ESA (`problem`: `small-graph`, `medium-graph`, `large-graph`).

## 4. Landscape
Ekzekutimi: `python landscape.py easy 300` dhe `python landscape.py medium 60`.
Fqinjësia: ndërrimi i dy pozicioneve në distancë `<= 30` (rreth 40 000 fqinjë). Matjet bëhen rreth zgjidhjes min-degree.

| Madhësia | easy (n=1357) | medium (n=1399) |
|---|---|---|
| Hapësira e kërkimit | `n! ≈ 10^3664`, me `n` pragje | `n! ≈ 10^3795` |
| HV(min-degree) | 652 927 | 342 939 |
| HV(permutacion i rastësishëm) | 430 699 | 125 892 |
| Fqinjë më të mirë / të barabartë / më të këqij | 0% / 98.3% / 1.7% | 0% / 98.3% / 1.7% |
| Ndryshimi i HV i fqinjëve (min / mesatare) | -13 195 / -145.7 | -15 491 / -258.2 |
| Random walk (HV ndryshon në) | 0 nga 299 hapa (nga një HV më e ulët) | 1 nga 59 hapa, `ρ(1) = 0.965` |
| Koha e një vlerësimi | ~0.06 s | ~0.23 s |

**Interpretimi:** landscape-i është **shumë neutral**: 98% e swap-eve nuk e ndryshojnë HV (ndryshojnë vetëm renditjen
e nyjeve që nuk ndikojnë në gjerësinë maksimale), dhe asnjë nga fqinjët e mostruar nuk e përmirëson zgjidhjen min-degree.
Rreth zgjidhjes min-degree ka rrjet të gjerë plateau-sh me HV të barabartë dhe pak ulje të forta, ndaj SA mbi gjithë
permutacionin përmirëson pak (versioni v2). Përmirësimi vjen nga: (1) rinisje të rastësishme të min-degree që gjejnë
plateau tjetër, dhe (2) kërkim vetëm mbi "bërthamën" e dendur ku ndodh maksimumi i gjerësisë (versioni final).
Vlerësimi i shpejtë me bitset është i domosdoshëm sepse çdo hap kërkon një simulim të plotë të eliminimit.
