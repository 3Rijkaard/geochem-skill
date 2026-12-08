"""Tectonic discrimination diagrams.

Usage:
  python plot_discrimination.py <excel> --diagram rb_ynb ...
Diagrams: rb_ynb (Rb vs Y+Nb), rb_ybta (Rb vs Yb+Ta), y_nb (Y vs Nb),
  yb_ta (Yb vs Ta) after Pearce et al. (1984);
  zr_ti (Zr vs Ti) after Pearce & Cann (1973) / Vermeesch (2006);
  zr_ytiy (Zr/Y vs Ti/Y) after Pearce & Gale (1977).
"""
import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from geochem_style import apply_style, save_figure

# Pearce et al. (1984): linear ppm coordinates on log-log axes.
PEARCE84 = {
    "rb_ynb": {
        "x": "Y+Nb", "y": "Rb",
        "fields": {
            "syn-COLG": [(2, 80), (55, 300), (400, 2000), (2, 2000)],
            "WPG": [(400, 2000), (55, 300), (51.5, 8), (2000, 400), (2000, 2000)],
            "VAG": [(2, 80), (55, 300), (51.5, 8), (50, 1), (2, 1)],
            "ORG": [(50, 1), (51.5, 8), (2000, 400), (2000, 1)],
        },
        "labels": {"syn-COLG": (10, 1000), "VAG": (10, 10),
                   "WPG": (250, 250), "ORG": (1000, 10)},
        "xlim": (1, 3000), "ylim": (1, 3000),
    },
    "rb_ybta": {
        "x": "Yb+Ta", "y": "Rb",
        "fields": {
            "syn-COLG": [(0.5, 140), (6, 200), (50, 2000), (0.5, 2000)],
            "WPG": [(50, 2000), (6, 200), (6, 8), (200, 400), (200, 2000)],
            "VAG": [(0.5, 140), (6, 200), (6, 8), (6, 1), (0.5, 1)],
            "ORG": [(6, 1), (6, 8), (200, 400), (200, 1)],
        },
        "labels": {"syn-COLG": (3, 1000), "VAG": (3, 10),
                   "WPG": (30, 250), "ORG": (100, 10)},
        "xlim": (0.1, 500), "ylim": (1, 3000),
    },
    "y_nb": {
        "x": "Y", "y": "Nb",
        "fields": {
            "WPG": [(1, 2000), (25, 25), (1000, 400), (1000, 2000)],
            "ORG": [(1000, 400), (25, 25), (50, 10), (1000, 100)],
            "VAG+syn-COLG": [(40, 1), (50, 10), (1000, 100), (1000, 1)],
        },
        "labels": {"WPG": (100, 100), "ORG": (100, 10), "VAG+syn-COLG": (10, 30)},
        "xlim": (1, 2000), "ylim": (0.1, 2000),
    },
    "yb_ta": {
        "x": "Yb", "y": "Ta",
        "fields": {
            "syn-COLG": [(0.55, 20), (3, 2), (0.1, 0.35), (0.1, 20)],
            "WPG": [(0.55, 20), (3, 2), (100, 20)],
            "VAG": [(0.1, 0.35), (3, 2), (5, 1), (5, 0.05), (0.1, 0.05)],
            "ORG": [(5, 0.05), (5, 1), (100, 7), (100, 0.05)],
        },
        "labels": {"syn-COLG": (0.3, 2), "VAG": (0.3, 0.1),
                   "WPG": (5, 2), "ORG": (30, 0.1)},
        "xlim": (0.05, 200), "ylim": (0.02, 50),
    },
}

FIELD_COLOR = {"syn-COLG": "#f2d5c9", "WPG": "#c9e0c9", "VAG": "#c9d5e8",
               "ORG": "#e8e0c9", "VAG+syn-COLG": "#e0d5e8"}


def _xy(df, key, add=False):
    if key == "Y+Nb":
        return df["Y"] + df["Nb"]
    if key == "Yb+Ta":
        return df["Yb"] + df["Ta"]
    return df[key]


def plot_pearce84(df, args, cfg):
    x = _xy(df, cfg["x"], add=True)
    y = _xy(df, cfg["y"])
    fig, ax = plt.subplots(figsize=(7, 6))
    for fname, poly in cfg["fields"].items():
        xs, ys = zip(*poly)
        ax.fill(xs, ys, color=FIELD_COLOR.get(fname, "#eeeeee"),
                edgecolor="0.4", linewidth=0.6, alpha=0.5, zorder=0)
        lx, ly = cfg["labels"][fname]
        ax.text(lx, ly, fname, ha="center", va="center", fontsize=8,
                style="italic", color="0.25", zorder=1)
    for group, sub in df.groupby(args.group_col):
        ax.scatter(x.loc[sub.index], y.loc[sub.index], s=45,
                   edgecolor="k", linewidth=0.5, label=group, zorder=3)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(cfg["xlim"])
    ax.set_ylim(cfg["ylim"])
    ax.set_xlabel(f"{cfg['x']} (ppm)")
    ax.set_ylabel(f"{cfg['y']} (ppm)")
    ax.legend()
    fig.tight_layout()
    save_figure(fig, args.diagram, args.output, Path(args.excel).stem)


# Pearce & Cann (1973) Zr-Ti via Vermeesch (2006) LDA anchors (alr space)
_PC_ANCHORS = {
    "upper": ((-13.0, -4.28), (-7.0, -4.45)),   # OIB / MORB
    "lower": ((-13.0, -5.36), (-7.0, -4.72)),   # MORB / IAB
}


def _pc_boundary(segment, n=200):
    (a0, b0), (a1, b1) = segment
    t = np.linspace(-0.6, 1.6, n)
    a = a0 + (a1 - a0) * t
    b = b0 + (b1 - b0) * t
    ea, eb = np.exp(a), np.exp(b)
    denom = 1 + ea + eb
    return 1e6 * ea / denom, 1e6 * eb / denom


def plot_zr_ti(df, args):
    if not {"Zr", "Ti"}.issubset(df.columns):
        sys.exit("Zr and Ti columns required")
    fig, ax = plt.subplots(figsize=(7, 6))
    for seg in _PC_ANCHORS.values():
        zr, ti = _pc_boundary(seg)
        ax.plot(zr, ti, color="0.35", lw=1.2, zorder=1)
    for group, sub in df.groupby(args.group_col):
        ax.scatter(sub["Zr"], sub["Ti"], s=45, edgecolor="k",
                   linewidth=0.5, label=group, zorder=3)
    at_zr = 60.0
    upper = _pc_boundary(_PC_ANCHORS["upper"])
    lower = _pc_boundary(_PC_ANCHORS["lower"])
    top = float(np.interp(at_zr, upper[0], upper[1]))
    bottom = float(np.interp(at_zr, lower[0], lower[1]))
    for name, h in (("OIB", top * 1.9), ("MORB", np.sqrt(top * bottom)),
                    ("IAB", bottom / 2.2)):
        ax.text(at_zr, h, name, fontsize=10, style="italic", color="0.25",
                ha="center", va="center")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(10, 1000)
    ax.set_ylim(500, 30000)
    ax.set_xlabel("Zr (ppm)")
    ax.set_ylabel("Ti (ppm)")
    ax.legend()
    fig.tight_layout()
    save_figure(fig, "ZrTi", args.output, Path(args.excel).stem)


def plot_zr_ytiy(df, args):
    if not {"Zr", "Y", "Ti"}.issubset(df.columns):
        sys.exit("Zr, Y and Ti columns required")
    fig, ax = plt.subplots(figsize=(7, 6))
    ax.plot([513, 313], [0, 7.5], color="0.35", lw=1.4, zorder=1)
    ax.text(200, 5.0, "plate margin\nbasalts", fontsize=9, style="italic",
            ha="center", va="center", color="0.25")
    ax.text(750, 10.5, "within-plate\nbasalts", fontsize=9, style="italic",
            ha="center", va="center", color="0.25")
    x = df["Ti"] / df["Y"]
    y = df["Zr"] / df["Y"]
    for group, sub in df.groupby(args.group_col):
        ax.scatter(x.loc[sub.index], y.loc[sub.index], s=45,
                   edgecolor="k", linewidth=0.5, label=group, zorder=3)
    ax.set_xlim(0, 1200)
    ax.set_ylim(0, 18)
    ax.set_xlabel("Ti/Y")
    ax.set_ylabel("Zr/Y")
    ax.legend()
    fig.tight_layout()
    save_figure(fig, "ZrY_TiY", args.output, Path(args.excel).stem)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("excel")
    ap.add_argument("--diagram", choices=["rb_ynb", "rb_ybta", "y_nb", "yb_ta",
                                          "zr_ti", "zr_ytiy"], required=True)
    ap.add_argument("--group-col", default="Group")
    ap.add_argument("--output", default="output")
    args = ap.parse_args()

    apply_style()
    df = pd.read_excel(args.excel)
    if args.group_col not in df.columns:
        sys.exit(f"group column '{args.group_col}' not found")
    if args.diagram == "zr_ti":
        plot_zr_ti(df, args)
    elif args.diagram == "zr_ytiy":
        plot_zr_ytiy(df, args)
    else:
        cfg = PEARCE84[args.diagram]
        plot_pearce84(df, args, cfg)


if __name__ == "__main__":
    main()
