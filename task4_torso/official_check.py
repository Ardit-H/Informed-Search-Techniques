"""Verifikim me kodin ZYRTAR të vlerësimit të ESA (SpOC-3, Torso Decompositions).

Ekzekuton pa ndryshime skedarët në `official/` (udp_small_graph.py, udp_medium_graph.py, udp_large_graph.py)
mbi `solution_<graf>.json` dhe printon score-in zyrtar (`combine_scores` = -hypervolume).
Kërkon Python me: torch, pygmo, loguru, matplotlib (p.sh. conda: pygmo, pytorch-cpu, loguru, matplotlib-base).
Përdorimi:  python official_check.py <easy|medium|hard>
"""
import importlib.util
import json
import shutil
import sys
from pathlib import Path

import numpy as np

UDP_FILES = {"easy": "udp_small_graph.py", "medium": "udp_medium_graph.py", "hard": "udp_large_graph.py"}

name = sys.argv[1]
here = Path(__file__).resolve().parent
official_dir = here / "official"
udp_path = official_dir / UDP_FILES[name]

# Kodi zyrtar e kërkon grafin te "data/spoc3/torso/<graf>.gr" (në dosjen e tij ose në prindërit); e kopjojmë atje.
graph_dir = official_dir / "data" / "spoc3" / "torso"
graph_dir.mkdir(parents=True, exist_ok=True)
shutil.copy(here / "data" / f"{name}.gr", graph_dir / f"{name}.gr")

spec = importlib.util.spec_from_file_location(f"udp_{name}", udp_path)
official = importlib.util.module_from_spec(spec)
spec.loader.exec_module(official)                          # krijon udp = graph_torso_udp(...)

vectors = json.load(open(here / f"solution_{name}.json"))[0]["decisionVector"]
print(f"{name}: {len(vectors)} vektorë, n_nodes = {int(official.udp.n_nodes)}")
points = []
for i, x in enumerate(vectors):
    f = [int(v) for v in official.udp.fitness(x, index=i)]  # fitness zyrtar: [gjerësia, t]
    points.append(f)
    print(f"  x{i:02d}: fitness = {f}", flush=True)
print(f"SCORE ZYRTAR ({name}): {official.combine_scores(np.array(points, dtype=float))}")
