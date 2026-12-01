import argparse
import csv
import random
from collections import deque
from datetime import datetime
from pathlib import Path

import yaml

from network import Network
from algorithms import search


ALGOS = ["flooding", "informed_flooding", "random_walk", "informed_random_walk"]

FIELDS = [
    "config", "scenario", "ttl", "algorithm", "run",
    "source", "resource", "resource_home", "distance",
    "found", "messages", "nodes_involved",
]


def load_network(path):
    with open(path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    net = Network(**cfg)
    net.validate()
    return net


def bfs_distance(net, src, dst):
    if src == dst:
        return 0
    seen = {src}
    q = deque([(src, 0)])
    while q:
        node, d = q.popleft()
        for nb in net.neighbors(node):
            if nb == dst:
                return d + 1
            if nb not in seen:
                seen.add(nb)
                q.append((nb, d + 1))
    return -1


def gen_experiment(net, ttls, runs, rng, scenario):
    nodes = sorted(net.graph)
    all_res = [(n, r) for n, rs in net.resources.items() for r in rs]

    for ttl in ttls:
        cases = []
        for _ in range(runs):
            home, resource = rng.choice(all_res)
            source = rng.choice(nodes)
            cases.append((source, resource, home, bfs_distance(net, source, home)))

        for algo in ALGOS:
            if scenario == "warm":
                net.reset_cache()

            for i, (source, resource, home, dist) in enumerate(cases):
                if scenario == "cold":
                    net.reset_cache()

                r = search(net, source, resource, ttl, algo)

                yield {
                    "scenario": scenario,
                    "ttl": ttl,
                    "algorithm": algo,
                    "run": i,
                    "source": source,
                    "resource": resource,
                    "resource_home": home,
                    "distance": dist,
                    "found": int(r.found),
                    "messages": r.messages,
                    "nodes_involved": r.nodes_involved,
                }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("configs", nargs="+")
    p.add_argument("--outdir", default=None, help="padrao: out/{timestamp}")
    p.add_argument("--ttls", default="1,2,3,4,5")
    p.add_argument("--runs", type=int, default=50)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--scenario", choices=["cold", "warm", "both"], default="both")
    args = p.parse_args()

    ttls = [int(t) for t in args.ttls.split(",")]
    rng = random.Random(args.seed)
    all_rows = []

    for cfg_path in args.configs:
        net = load_network(cfg_path)
        print(f"Gerando para {cfg_path} ...")
        scenarios = ["cold", "warm"] if args.scenario == "both" else [args.scenario]
        for sc in scenarios:
            for row in gen_experiment(net, ttls, args.runs, rng, sc):
                row["config"] = cfg_path
                all_rows.append(row)

    if args.outdir:
        out_dir = Path(args.outdir)
    else:
        ts = datetime.now().strftime("%Y-%m-%d_%H%M%S")
        out_dir = Path("out") / ts
    out_dir.mkdir(parents=True, exist_ok=True)

    output = out_dir / "results.csv"
    with open(output, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(all_rows)

    print(f"\nRun: {out_dir}")
    print(f"CSV: {output} ({len(all_rows)} linhas)")


if __name__ == "__main__":
    main()