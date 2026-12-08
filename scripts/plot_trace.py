"""REE patterns and primitive-mantle spider diagrams.

Usage:
  python plot_trace.py <excel> [--diagram ree|spider] [--norm sun89|ms95|boynton] \
      [--group-col Group] [--output output]
"""
import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from geochem_style import apply_style, save_figure

REE_ORDER = ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"]
SPIDER_ORDER = ["Cs", "Rb", "Ba", "Th", "U", "Nb", "Ta", "K", "La", "Ce", "Pb",
                "Pr", "Sr", "P", "Nd", "Zr", "Hf", "Sm", "Eu", "Ti", "Dy", "Y",
                "Ho", "Er", "Tm", "Yb", "Lu"]

NORM = {
    "sun89": {
        "La": 0.237, "Ce": 0.612, "Pr": 0.095, "Nd": 0.467, "Sm": 0.153,
        "Eu": 0.058, "Gd": 0.2055, "Tb": 0.0374, "Dy": 0.254, "Ho": 0.0566,
        "Er": 0.1655, "Tm": 0.0255, "Yb": 0.170, "Lu": 0.0254, "Y": 1.57,
    },
    "ms95": {
        "La": 0.237, "Ce": 0.613, "Pr": 0.0928, "Nd": 0.457, "Sm": 0.148,
        "Eu": 0.0563, "Gd": 0.199, "Tb": 0.0361, "Dy": 0.246, "Ho": 0.0546,
        "Er": 0.160, "Tm": 0.0247, "Yb": 0.161, "Lu": 0.0246, "Y": 1.57,
    },
    "boynton": {
        "La": 0.310, "Ce": 0.808, "Pr": 0.122, "Nd": 0.600, "Sm": 0.195,
        "Eu": 0.0735, "Gd": 0.259, "Tb": 0.0474, "Dy": 0.322, "Ho": 0.0718,
        "Er": 0.210, "Tm": 0.0324, "Yb": 0.209, "Lu": 0.0322,
    },
}

PM_NORM = {
    "Cs": 0.032, "Rb": 0.635, "Ba": 6.989, "Th": 0.085, "U": 0.021,
    "Nb": 0.713, "Ta": 0.041, "K": 250.0, "La": 0.687, "Ce": 1.775,
    "Pb": 0.185, "Pr": 0.276, "Sr": 21.1, "P": 95.0, "Nd": 1.354,
    "Zr": 11.2, "Hf": 0.309, "Sm": 0.444, "Eu": 0.168, "Ti": 1300.0,
    "Gd": 0.596, "Tb": 0.108, "Dy": 0.737, "Y": 4.55, "Ho": 0.164,
    "Er": 0.480, "Tm": 0.074, "Yb": 0.493, "Lu": 0.074,
}
NORM_LABEL = {"sun89": "CI chondrite (Sun & McDonough, 1989)",
              "ms95": "CI chondrite (McDonough & Sun, 1995)",
              "boynton": "Chondrite (Boynton, 1984)"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("excel")
    ap.add_argument("--diagram", choices=["ree", "spider"], default="ree")
    ap.add_argument("--norm", choices=list(NORM), default="sun89")
    ap.add_argument("--group-col", default="Group")
    ap.add_argument("--output", default="output")
    args = ap.parse_args()

    apply_style()
    df = pd.read_excel(args.excel)
    if args.group_col not in df.columns:
        sys.exit(f"group column '{args.group_col}' not found")

    if args.diagram == "ree":
        order = REE_ORDER
        norm = NORM[args.norm]
        ylabel = "Sample / Chondrite"
        name = f"REE_{args.norm}"
    else:
        order = SPIDER_ORDER
        norm = PM_NORM
        ylabel = "Sample / Primitive Mantle"
        name = "Spider"

    present = [e for e in order if e in df.columns]
    if len(present) < 5:
        sys.exit("too few trace-element columns found")

    fig, ax = plt.subplots(figsize=(8, 5.5))
    x = range(len(present))
    seen = set()
    for group, sub in df.groupby(args.group_col):
        for _, row in sub.iterrows():
            vals = [row[e] / norm[e] if pd.notna(row[e]) and norm.get(e) else None
                    for e in present]
            label = group if group not in seen else None
            seen.add(group)
            ax.plot(x, vals, marker="o", markersize=3.5, linewidth=0.9,
                    label=label)
    ax.set_xticks(list(x))
    ax.set_xticklabels(present)
    ax.set_yscale("log")
    ax.set_ylabel(ylabel)
    ax.set_xlabel("")
    ax.legend()
    fig.tight_layout()
    save_figure(fig, name, args.output, Path(args.excel).stem)
    if args.diagram == "ree":
        print(f"normalization: {NORM_LABEL[args.norm]}")
    else:
        print("normalization: Primitive Mantle (Sun & McDonough, 1989)")


if __name__ == "__main__":
    main()
