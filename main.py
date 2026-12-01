import argparse
import random

import yaml

from network import Network
from algorithms import search


ALGOS = ["flooding", "informed_flooding", "random_walk", "informed_random_walk"]


def load_network(path):
    with open(path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    net = Network(**cfg)
    net.validate()
    return net


def cmd_validate(args):
    net = load_network(args.config)
    total_res = sum(len(rs) for rs in net.resources.values())
    print(f"OK — {len(net.graph)} nós, {len(net.edges)} arestas, {total_res} recursos")


def cmd_search(args):
    net = load_network(args.config)
    r = search(net, args.node, args.resource, args.ttl, args.algo)
    print(f"Encontrado: {'sim' if r.found else 'não'}")
    if r.found:
        print(f"Detentor: {r.holder}")
    print(f"Mensagens: {r.messages}")
    print(f"Nós envolvidos: {r.nodes_involved}")


def cmd_compare(args):
    net = load_network(args.config)
    nodes = sorted(net.graph)
    resources = sorted((n, r) for n, rs in net.resources.items() for r in rs)

    random.seed(args.seed)
    holder, target = random.choice(resources)
    print(f"Recurso alvo: {target} (inicialmente em {holder})\n")
    print(f"{'Algoritmo':<25}{'Mensagens':>12}{'Nós':>8}{'Sucesso':>10}")
    print("-" * 55)

    for algo in ALGOS:
        net.reset_cache()
        msgs = total_nodes = found = 0
        for _ in range(args.runs):
            source = random.choice(nodes)
            r = search(net, source, target, args.ttl, algo)
            msgs += r.messages
            total_nodes += r.nodes_involved
            found += r.found
        print(
            f"{algo:<25}{msgs / args.runs:>12.2f}"
            f"{total_nodes / args.runs:>8.2f}{100 * found / args.runs:>9.1f}%"
        )


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)

    v = sub.add_parser("validate")
    v.add_argument("config")
    v.set_defaults(func=cmd_validate)

    s = sub.add_parser("search")
    s.add_argument("config")
    s.add_argument("--node", required=True)
    s.add_argument("--resource", required=True)
    s.add_argument("--ttl", type=int, required=True)
    s.add_argument("--algo", required=True, choices=ALGOS)
    s.set_defaults(func=cmd_search)

    c = sub.add_parser("compare")
    c.add_argument("config")
    c.add_argument("--ttl", type=int, required=True)
    c.add_argument("--runs", type=int, default=30)
    c.add_argument("--seed", type=int, default=42)
    c.set_defaults(func=cmd_compare)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()