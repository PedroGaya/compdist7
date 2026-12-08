import argparse
import math
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import yaml


def latest_run(outroot="out"):
    root = Path(outroot)
    if not root.exists():
        return None
    runs = [p for p in root.iterdir() if p.is_dir() and p.name != "combined"]
    if not runs:
        return None
    return max(runs, key=lambda p: p.name)


def _edges(cfg):
    out = []
    for e in cfg["edges"]:
        if isinstance(e, str):
            a, b = [x.strip() for x in e.split(",")]
        else:
            a, b = e
        out.append((a, b))
    return out


def _resources(cfg, node):
    rs = cfg["resources"][node]
    if isinstance(rs, str):
        rs = [r.strip() for r in rs.split(",") if r.strip()]
    return rs


def render_network(cfg, net_name, path):
    nodes = list(cfg["resources"].keys())
    n = len(nodes)
    pos = {}
    for i, node in enumerate(nodes):
        angle = 2 * math.pi * i / n - math.pi / 2
        pos[node] = (math.cos(angle), math.sin(angle))

    fig, ax = plt.subplots(figsize=(11, 11))

    for a, b in _edges(cfg):
        x1, y1 = pos[a]
        x2, y2 = pos[b]
        ax.plot([x1, x2], [y1, y2], color="#9aa", lw=1.8, zorder=1)

    for node, (x, y) in pos.items():
        ax.scatter([x], [y], s=1800, color="#1f77b4",
                   edgecolor="white", linewidth=2.5, zorder=2)
        ax.annotate(node, (x, y), color="white", fontweight="bold",
                    ha="center", va="center", fontsize=13, zorder=3)

        rs = _resources(cfg, node)
        label = ", ".join(rs) if rs else "(vazio)"
        norm = math.hypot(x, y) or 1
        ox = x / norm * 0.22
        oy = y / norm * 0.22
        ax.annotate(label, (x + ox, y + oy), ha="center", va="center",
                    fontsize=9, color="#222",
                    bbox=dict(boxstyle="round,pad=0.4", fc="#eef4fa",
                              ec="#99b", lw=0.8),
                    zorder=4)

    ax.set_xlim(-1.6, 1.6)
    ax.set_ylim(-1.6, 1.6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(f"{net_name} - Rede P2P ({n} nos, {len(_edges(cfg))} arestas)",
                 fontsize=14)

    fig.tight_layout()
    fig.savefig(path, dpi=130, bbox_inches="tight")
    plt.close(fig)
    print(f"  {path.name}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("config", help="arquivo de configuracao (ex: test.yaml)")
    p.add_argument("--run", default=None)
    p.add_argument("--outroot", default="out")
    args = p.parse_args()

    with open(args.config, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    net_name = Path(args.config).stem

    if args.run:
        run_dir = Path(args.run)
    else:
        run_dir = latest_run(args.outroot)
        if run_dir is None:
            ts = datetime.now().strftime("%Y-%m-%d_%H%M%S")
            run_dir = Path(args.outroot) / f"{net_name}_{ts}"

    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "network.txt").write_text(net_name, encoding="utf-8")
    print(f"Rede: {net_name}")
    print(f"Run : {run_dir}")
    render_network(cfg, net_name, run_dir / "network.png")


if __name__ == "__main__":
    main()