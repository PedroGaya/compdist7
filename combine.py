import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.image as mpimg


def list_runs(outroot):
    root = Path(outroot)
    if not root.exists():
        return []
    return sorted(
        [p for p in root.iterdir() if p.is_dir() and p.name != "combined"],
        key=lambda p: p.name,
        reverse=True,
    )


def read_network_name(run_dir):
    p = Path(run_dir) / "network.txt"
    if p.exists():
        return p.read_text(encoding="utf-8").strip()
    return Path(run_dir).name


def collect_images(runs):
    index = {}
    for run in runs:
        net = read_network_name(run)
        for png in sorted(run.glob("*.png")):
            key = (net, png.name)
            index.setdefault(key, []).append((run, png))
    return index


def build_combined(entries, out_path, title, n_max):
    picked = entries[:n_max]
    if len(picked) < 2:
        return False

    first = mpimg.imread(picked[0][1])
    h, w = first.shape[:2]
    aspect = h / w

    n = len(picked)
    subplot_w = 9
    subplot_h = subplot_w * aspect + 0.8

    fig, axes = plt.subplots(1, n, figsize=(subplot_w * n, subplot_h))
    if n == 1:
        axes = [axes]

    for ax, (run, png) in zip(axes, picked):
        img = mpimg.imread(png)
        ax.imshow(img)
        ax.set_title(run.name, fontsize=12)
        ax.axis("off")

    fig.suptitle(title, fontsize=14, fontweight="bold", y=0.99)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(out_path, dpi=130, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)
    return True


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--outroot", default="out")
    p.add_argument("--combined", default=None)
    p.add_argument("--n", type=int, default=3)
    args = p.parse_args()

    runs = list_runs(args.outroot)
    if len(runs) < 2:
        raise SystemExit(
            f"precisa de pelo menos 2 runs em {args.outroot}/ (encontrei {len(runs)})"
        )

    combined_dir = Path(args.combined) if args.combined else Path(args.outroot) / "combined"
    combined_dir.mkdir(parents=True, exist_ok=True)

    index = collect_images(runs)
    print(f"Runs encontradas: {len(runs)}")
    print(f"Grupos (network, graph): {len(index)}")
    print(f"Saida: {combined_dir}\n")

    made = skipped = 0
    for (net, filename), entries in sorted(index.items()):
        if len(entries) < 2:
            print(f"  PULADO ({len(entries)} run): {net} | {filename}")
            skipped += 1
            continue
        out_path = combined_dir / f"{net}_{filename}"
        title = f"{net} | {filename}"
        if build_combined(entries, out_path, title, n_max=args.n):
            print(f"  {out_path.name} ({len(entries[:args.n])} runs)")
            made += 1
        else:
            skipped += 1

    print(f"\nConcluido: {made} combinados, {skipped} pulados")


if __name__ == "__main__":
    main()