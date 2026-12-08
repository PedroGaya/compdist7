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
    "found", "messages", "nodes_involved", "trace_file",
]


def load_network(path):
    with open(path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    net = Network(**cfg)
    net.validate()
    return net


def nearest_holder(net, src, resource):
    if net.has_resource(src, resource):
        return src, 0
    seen = {src}
    q = deque([(src, 0)])
    while q:
        node, d = q.popleft()
        for nb in net.neighbors(node):
            if nb in seen:
                continue
            if net.has_resource(nb, resource):
                return nb, d + 1
            seen.add(nb)
            q.append((nb, d + 1))
    return None, -1


def gen_experiment(net, ttls, runs, rng, scenario, trace_every):
    nodes = sorted(net.graph)
    all_resources = sorted({r for rs in net.resources.values() for r in rs})

    for ttl in ttls:
        cases = []
        for _ in range(runs):
            resource = rng.choice(all_resources)
            source = rng.choice(nodes)
            home, dist = nearest_holder(net, source, resource)
            cases.append((source, resource, home, dist))

        for algo in ALGOS:
            if scenario == "warm":
                net.reset_cache()

            for i, (source, resource, home, dist) in enumerate(cases):
                if scenario == "cold":
                    net.reset_cache()

                save_trace = trace_every > 0 and i % trace_every == 0
                trace = [] if save_trace else None
                trace_file = (
                    f"traces/trace_{scenario}_{algo}_ttl{ttl}_run{i:04d}.txt"
                    if save_trace else ""
                )

                r = search(net, source, resource, ttl, algo, trace=trace)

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
                    "trace_file": trace_file,
                }, trace


def write_trace(path, row, trace):
    lines = ["# search trace"]
    for k in ["scenario", "algorithm", "ttl", "run", "source",
              "resource", "resource_home", "distance", "found",
              "messages", "nodes_involved"]:
        lines.append(f"{k}: {row[k]}")
    lines.append("")
    lines.append("# trace (step | kind | from | to | ttl_after)")
    if not trace:
        lines.append("(no messages exchanged)")
    else:
        for e in trace:
            ttl = str(e.ttl_remaining) if e.ttl_remaining is not None else "-"
            lines.append(f"{e.step:3d} | {e.kind:10s} | {e.from_node} | {e.to_node} | {ttl}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("configs", nargs="+")
    p.add_argument("--outroot", default="out")
    p.add_argument("--ttls", default="1,2,3,4,5")
    p.add_argument("--runs", type=int, default=50)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--scenario", choices=["cold", "warm", "both"], default="both")
    p.add_argument("--trace-every", type=int, default=10,
                   help="salva trace a cada N runs; 0 desabilita")
    args = p.parse_args()

    ttls = [int(t) for t in args.ttls.split(",")]
    rng = random.Random(args.seed)
    ts = datetime.now().strftime("%Y-%m-%d_%H%M%S")

    for cfg_path in args.configs:
        net = load_network(cfg_path)
        net_name = Path(cfg_path).stem
        out_dir = Path(args.outroot) / f"{net_name}_{ts}"
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "network.txt").write_text(net_name, encoding="utf-8")

        traces_dir = out_dir / "traces"
        if args.trace_every > 0:
            traces_dir.mkdir(exist_ok=True)

        print(f"Rede: {net_name}")
        print(f"Run : {out_dir}")

        all_rows = []
        scenarios = ["cold", "warm"] if args.scenario == "both" else [args.scenario]
        n_traces = 0
        for sc in scenarios:
            for row, trace in gen_experiment(
                net, ttls, args.runs, rng, sc, args.trace_every
            ):
                row["config"] = cfg_path
                all_rows.append(row)
                if row["trace_file"]:
                    write_trace(out_dir / row["trace_file"], row, trace)
                    n_traces += 1

        output = out_dir / "results.csv"
        with open(output, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(all_rows)

        print(f"CSV : {output} ({len(all_rows)} linhas)")
        if args.trace_every > 0:
            print(f"Traces: {traces_dir}/ ({n_traces} arquivos)")
        print()


if __name__ == "__main__":
    main()