import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


ALGOS = ["flooding", "informed_flooding", "random_walk", "informed_random_walk"]

STYLE = {
    "flooding":             dict(color="#1f77b4", marker="o", ms=14, mfc="none", mew=2.4, ls="-",  lw=3.5, z=4),
    "informed_flooding":    dict(color="#ff7f0e", marker="o", ms=7,  mfc="#ff7f0e", mew=0.0, ls="-",  lw=1.5, z=5),
    "random_walk":          dict(color="#2ca02c", marker="s", ms=14, mfc="none", mew=2.4, ls="--", lw=3.5, z=2),
    "informed_random_walk": dict(color="#d62728", marker="s", ms=7,  mfc="#d62728", mew=0.0, ls="--", lw=1.5, z=3),
}


def latest_run(outroot="out"):
    root = Path(outroot)
    if not root.exists():
        raise SystemExit(f"pasta nao encontrada: {root}/")
    runs = [p for p in root.iterdir() if p.is_dir() and p.name != "combined"]
    if not runs:
        raise SystemExit(f"nenhuma run em {root}/")
    return max(runs, key=lambda p: p.name)


def read_network_name(run_dir):
    p = Path(run_dir) / "network.txt"
    if p.exists():
        return p.read_text(encoding="utf-8").strip()
    return Path(run_dir).name


def _save(fig, path):
    fig.tight_layout()
    fig.savefig(path, dpi=130, bbox_inches="tight")
    plt.close(fig)
    print(f"  {path.name}")


def _draw(ax, wide):
    for algo in ALGOS:
        if algo not in wide.columns:
            continue
        s = STYLE[algo]
        ax.plot(
            wide.index, wide[algo],
            label=algo,
            color=s["color"],
            marker=s["marker"],
            markersize=s["ms"],
            markerfacecolor=s["mfc"],
            markeredgecolor=s["color"],
            markeredgewidth=s["mew"],
            linestyle=s["ls"],
            linewidth=s["lw"],
            zorder=s["z"],
        )
    ax.grid(True, alpha=0.3)
    ax.margins(y=0.15)
    ax.legend()


def plot_metric_vs_ttl(df, metric, ylabel, title, path, ylim=None):
    g = df.groupby(["ttl", "algorithm"])[metric].mean().unstack()
    if g.empty:
        print(f"  PULADO (sem dados): {path.name}")
        return
    fig, ax = plt.subplots(figsize=(9, 5))
    _draw(ax, g)
    ax.set(xlabel="TTL", ylabel=ylabel, title=title)
    if ylim:
        ax.set_ylim(*ylim)
    _save(fig, path)


def plot_cost_per_success(df, path, title):
    sub = df[df.found == 1]
    if sub.empty:
        print(f"  PULADO (sem acertos): {path.name}")
        return
    g = sub.groupby(["ttl", "algorithm"])["messages"].mean().unstack()
    fig, ax = plt.subplots(figsize=(9, 5))
    _draw(ax, g)
    ax.set(xlabel="TTL", ylabel="Mensagens por busca bem-sucedida", title=title)
    _save(fig, path)


def plot_messages_by_distance(df, path, title):
    if df.empty:
        print(f"  PULADO (sem dados): {path.name}")
        return
    ttl_max = df.ttl.max()
    sub = df[df.ttl == ttl_max]
    g = sub.groupby(["distance", "algorithm"])["messages"].mean().unstack()
    fig, ax = plt.subplots(figsize=(9, 5))
    _draw(ax, g)
    ax.set(xlabel="Distancia real (saltos)", ylabel="Mensagens medias", title=title)
    _save(fig, path)


def plot_summary_bars(df, path, title_prefix):
    if df.empty:
        print(f"  PULADO (sem dados): {path.name}")
        return
    ttl_max = df.ttl.max()
    sub = df[df.ttl == ttl_max]
    agg = (
        sub.groupby("algorithm")
        .agg(msgs=("messages", "mean"), success=("found", "mean"))
        .reindex([a for a in ALGOS if a in sub.algorithm.values])
    )
    colors = [STYLE[a]["color"] for a in agg.index]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    ax1.bar(agg.index, agg.msgs, color=colors)
    ax1.set(ylabel="Mensagens medias", title=f"{title_prefix} - mensagens (TTL = {ttl_max})")
    ax1.tick_params(axis="x", rotation=20)

    ax2.bar(agg.index, agg.success, color=colors)
    ax2.set(ylabel="Taxa de sucesso", ylim=(0, 1.05), title=f"{title_prefix} - sucesso (TTL = {ttl_max})")
    ax2.tick_params(axis="x", rotation=20)

    _save(fig, path)


def plot_learning(warm, path, net_name):
    df = warm[warm.algorithm.str.startswith("informed")]
    if df.empty:
        print(f"  PULADO (sem dados informed em warm): {path.name}")
        return
    g = df.groupby(["run", "algorithm"])["messages"].mean().unstack()
    fig, ax = plt.subplots(figsize=(9, 5))
    _draw(ax, g)
    ax.set(xlabel="Execucao", ylabel="Mensagens medias",
           title=f"{net_name} - Aprendizado do cache (cenario warm)")
    ymax = max(g.max().max(), 1)
    ax.set_ylim(bottom=-ymax * 0.05)
    _save(fig, path)


def write_summary_md(df, path, net_name):
    lines = [f"# Resumo dos resultados - {net_name}\n"]
    for sc in ["cold", "warm"]:
        sdf = df[df.scenario == sc]
        if sdf.empty:
            continue
        lines.append(f"\n## Cenario: `{sc}`\n")
        lines.append("| TTL | Algoritmo | Mensagens (media) | Nos (media) | Sucesso |")
        lines.append("|----:|-----------|------------------:|------------:|--------:|")
        g = (
            sdf.groupby(["ttl", "algorithm"])
            .agg(msgs=("messages", "mean"),
                 nodes=("nodes_involved", "mean"),
                 succ=("found", "mean"))
            .reset_index()
            .sort_values(["ttl", "algorithm"])
        )
        for _, r in g.iterrows():
            lines.append(
                f"| {r.ttl} | {r.algorithm} | {r.msgs:.2f} | "
                f"{r.nodes:.2f} | {r.succ*100:.1f}% |"
            )
    path.write_text("\n".join(lines), encoding="utf-8")
    print(f"  {path.name}")


def _run_scenario(name, df, out, net_name):
    if df.empty:
        print(f"\nAVISO: nenhum dado para cenario '{name}' - pulando")
        return
    print(f"\nCenario '{name}' ({len(df)} linhas):")
    prefix = f"{net_name} - cenario {name}"
    plot_metric_vs_ttl(df, "messages", "Mensagens medias",
                       f"{prefix} - mensagens vs TTL",
                       out / f"{name}_01_mensagens_por_ttl.png")
    plot_metric_vs_ttl(df, "found", "Taxa de sucesso",
                       f"{prefix} - sucesso vs TTL",
                       out / f"{name}_02_sucesso_por_ttl.png", ylim=(-0.05, 1.05))
    plot_metric_vs_ttl(df, "nodes_involved", "Nos envolvidos",
                       f"{prefix} - cobertura vs TTL",
                       out / f"{name}_03_nos_por_ttl.png")
    plot_cost_per_success(df, out / f"{name}_04_custo_por_sucesso.png",
                          f"{prefix} - custo efetivo")
    plot_messages_by_distance(df, out / f"{name}_05_mensagens_por_distancia.png",
                              f"{prefix} - mensagens vs distancia")
    plot_summary_bars(df, out / f"{name}_06_resumo_ttl_max.png", prefix)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("run", nargs="?", help="diretorio da run (padrao: mais recente em out/)")
    p.add_argument("--outroot", default="out")
    args = p.parse_args()

    run_dir = Path(args.run) if args.run else latest_run(args.outroot)
    if not run_dir.is_dir():
        raise SystemExit(f"nao e diretorio: {run_dir}")

    csv_path = run_dir / "results.csv"
    if not csv_path.exists():
        raise SystemExit(f"CSV nao encontrado: {csv_path}")

    net_name = read_network_name(run_dir)
    df = pd.read_csv(csv_path)
    print(f"Rede: {net_name}")
    print(f"CSV: {csv_path} ({len(df)} linhas)")
    print(f"Cenarios: {sorted(df.scenario.unique())}")

    _run_scenario("cold", df[df.scenario == "cold"], run_dir, net_name)
    _run_scenario("warm", df[df.scenario == "warm"], run_dir, net_name)

    print("\nCenario 'warm' - aprendizado:")
    plot_learning(df[df.scenario == "warm"], run_dir / "warm_07_aprendizado_cache.png", net_name)

    print("\nResumo:")
    write_summary_md(df, run_dir / "resumo.md", net_name)

    n = len(list(run_dir.glob("*.png")))
    print(f"\nConcluido: {n} PNGs em {run_dir}/")


if __name__ == "__main__":
    main()