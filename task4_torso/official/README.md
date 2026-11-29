# Kodi zyrtar i vlerësimit të ESA (SpOC-3, Torso Decompositions)

Skedarët e mëposhtëm janë kopjuar **pa ndryshime** nga faqja e problemeve të sfidës
(https://optimise.esa.int/challenge/spoc-3-torso-decompositions/Problems), organizuar nga ESA Advanced Concepts Team
(SpOC 3, GECCO 2024). Janë kodi zyrtar i vlerësimit (`graph_torso_udp` dhe `combine_scores`) për secilin problem.
Përdoren vetëm për të verifikuar zgjidhjet tona, shih `../official_check.py`.

| Skedari | Problemi | Graf | Burimi |
|---|---|---|---|
| `udp_small_graph.py` | small-graph | `easy.gr` | https://api.optimize.esa.int/media/problems/spoc-3-torso-decompositions-small-graph-1711380312223.py |
| `udp_medium_graph.py` | medium-graph | `medium.gr` | https://api.optimize.esa.int/media/problems/spoc-3-torso-decompositions-medium-graph-1711380328535.py |
| `udp_large_graph.py` | large-graph | `hard.gr` | https://api.optimize.esa.int/media/problems/spoc-3-torso-decompositions-large-graph-1711380341869.py |

Ekzekutimi (nga `task4_torso`, me Python që ka torch, pygmo, loguru dhe matplotlib):
`python official_check.py easy|medium|hard`
