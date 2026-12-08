import argparse
import sys
from pathlib import Path

import pandas as pd


def check_cold(df):
    errors = []
    cold = df[df.scenario == "cold"]
    for algo in ["flooding", "informed_flooding", "random_walk", "informed_random_walk"]:
        sub = cold[(cold.algorithm == algo) & (cold.found == 1)]
        bad = sub[sub.distance > sub.ttl]
        if not bad.empty:
            errors.append(
                f"{algo}: {len(bad)} linhas com found=1 e distance > ttl em cold"
            )
    return errors


def check_messages(df):
    errors = []
    if (df.messages < 0).any():
        errors.append(f"{(df.messages < 0).sum()} linhas com messages < 0")
    if (df.nodes_involved < 1).any():
        errors.append(f"{(df.nodes_involved < 1).sum()} linhas com nodes_involved < 1")
    local = df[df.distance == 0]
    if not local.empty:
        bad = local[local.messages != 0]
        if not bad.empty:
            errors.append(f"{len(bad)} linhas com distance=0 e messages != 0")
        bad = local[local.nodes_involved != 1]
        if not bad.empty:
            errors.append(f"{len(bad)} linhas com distance=0 e nodes_involved != 1")
    return errors


def info_warm_cache(df):
    warm = df[df.scenario == "warm"]
    informed = warm[warm.algorithm.str.startswith("informed")]
    if informed.empty:
        return
    shortcuts = informed[(informed.found == 1) & (informed.distance > informed.ttl)]
    if not shortcuts.empty:
        print(f"  info: {len(shortcuts)} shortcuts via cache em warm (esperado)")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("csv", nargs="?", default=None,
                   help="CSV (padrao: run mais recente em out/)")
    p.add_argument("--outroot", default="out")
    args = p.parse_args()

    if args.csv:
        csv_path = Path(args.csv)
    else:
        root = Path(args.outroot)
        runs = sorted(
            [p for p in root.iterdir() if p.is_dir() and p.name != "combined"],
            key=lambda p: p.name,
        )
        if not runs:
            raise SystemExit(f"nenhuma run em {root}/")
        csv_path = runs[-1] / "results.csv"

    if not csv_path.exists():
        raise SystemExit(f"CSV nao encontrado: {csv_path}")

    df = pd.read_csv(csv_path)
    print(f"CSV: {csv_path}")
    print(f"Linhas: {len(df)}")

    errors = []
    errors += check_cold(df)
    errors += check_messages(df)
    info_warm_cache(df)

    if errors:
        print("\nFALHAS:")
        for e in errors:
            print(f"  - {e}")
        sys.exit(1)

    print("\nOK: todos os invariantes passaram")


if __name__ == "__main__":
    main()