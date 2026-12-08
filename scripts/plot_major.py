"""TAS classification diagram and Harker plots for major-element data.

Usage:
  python plot_major.py <excel> [--output DIR] [--group-col Group] \
      [--model lebas|middlemost] [--no-normalize]
"""
import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from geochem_style import apply_style, save_figure

MAJORS = ["SiO2", "TiO2", "Al2O3", "Fe2O3T", "MnO", "MgO", "CaO", "Na2O", "K2O", "P2O5"]

TAS_FIELDS = {
    "lebas": {
        "F": ("Foidite", [(35, 9), (37, 14), (52.5, 18), (52.5, 14), (48.4, 11.5),
                          (45, 9.4), (41, 7), (41, 3), (37, 3)]),
        "Pc": ("Picrobasalt", [(41, 3), (45, 3), (45, 2), (45, 0), (41, 0)]),
        "Ba": ("Alkali basalt", [(45, 5), (52, 5), (45, 2)]),
        "Bs": ("Subalkali basalt", [(45, 2), (52, 5), (52, 0), (45, 0)]),
        "O1": ("Basaltic andesite", [(52, 0), (52, 5), (57, 5.9), (57, 0)]),
        "O2": ("Andesite", [(57, 0), (57, 5.9), (63, 7), (63, 0)]),
        "O3": ("Dacite", [(63, 0), (63, 7), (69, 8), (77.3, 0)]),
        "S1": ("Trachybasalt", [(45, 5), (49.4, 7.3), (52, 5)]),
        "S2": ("Basaltic trachy-andesite", [(49.4, 7.3), (53, 9.3), (57, 5.9), (52, 5)]),
        "S3": ("Trachyandesite", [(53, 9.3), (57.6, 11.7), (61, 8.6), (63, 7), (57, 5.9)]),
        "T1": ("Trachyte", [(57.6, 11.7), (61, 13.5), (63, 16.2), (69, 13), (61, 8.6)]),
        "T2": ("Trachydacite", [(61, 8.6), (69, 13), (69, 8), (63, 7)]),
        "U1": ("Tephrite", [(41, 3), (41, 7), (45, 9.4), (49.4, 7.3), (45, 5), (45, 3)]),
        "U2": ("Phonotephrite", [(45, 9.4), (48.4, 11.5), (53, 9.3), (49.4, 7.3)]),
        "U3": ("Tephriphonolite", [(48.4, 11.5), (52.5, 14), (57.6, 11.7), (53, 9.3)]),
        "Ph": ("Phonolite", [(52.5, 14), (52.5, 18), (57, 18), (63, 16.2), (61, 13.5), (57.6, 11.7)]),
        "R": ("Rhyolite", [(69, 8), (69, 13), (85.9, 6.8), (87.5, 4.7), (77.3, 0)]),
    },
    "middlemost": {
        "R": ("Rhyolite / Granite", [(69, 8), (71.8, 13.5), (85.9, 6.8), (87.5, 4.7), (77.3, 0)]),
        "T1": ("Trachyte / Syenite", [(57.6, 11.7), (61, 13.5), (63, 16.2), (71.8, 13.5), (61, 8.6)]),
        "T2": ("Trachydacite / Quartz monzonite", [(61, 8.6), (71.8, 13.5), (69, 8), (63, 7)]),
    },
}
FIELD_COLORS = {
    "F": "#e8d8f0", "Pc": "#d0e8c8", "Ba": "#f5e0c8", "Bs": "#c8e0e8",
    "O1": "#f0e0b8", "O2": "#e8c8c8", "O3": "#d8c8e8", "S1": "#e0e8c8",
    "S2": "#c8e8d0", "S3": "#e0d0c8", "T1": "#c8d0e8", "T2": "#d0c8e0",
    "U1": "#e8e0c0", "U2": "#d8e0d0", "U3": "#e0d8c8", "Ph": "#d0d8e8",
    "R": "#f0d0d0",
}


def _resolve_columns(df, names):
    found = [c for c in df.columns if c in names]
    missing = [n for n in names if n not in found]
    return found, missing


def load_majors(path):
    df = pd.read_excel(path)
    cols, missing = _resolve_columns(df, MAJORS)
    if missing:
        sys.exit(f"missing major-oxide columns: {missing}")
    return df, cols


def normalize_anhydrous(df, cols):
    df = df.copy()
    df[cols] = df[cols].div(df[cols].sum(axis=1), axis=0) * 100.0
    return df


def plot_tas(ax, df, group_col, model):
    fields = dict(TAS_FIELDS["lebas"])
    fields.update(TAS_FIELDS.get(model, {}))
    for key, (name, poly) in fields.items():
        xs, ys = zip(*poly)
        ax.fill(xs, ys, color=FIELD_COLORS.get(key, "#eeeeee"),
                edgecolor="0.4", linewidth=0.6, alpha=0.55, zorder=0)
        cx, cy = np.mean(xs), np.mean(ys)
        ax.text(cx, cy, name, ha="center", va="center", fontsize=7,
                style="italic", color="0.25", zorder=1)
    for group, sub in df.groupby(group_col):
        ax.scatter(sub["SiO2"], sub["Na2O"] + sub["K2O"], s=45,
                   edgecolor="k", linewidth=0.5, label=group, zorder=3)
    ax.set_xlabel(r"SiO$_2$ (wt.%)")
    ax.set_ylabel(r"Na$_2$O + K$_2$O (wt.%)")
    ax.set_xlim(35, 80)
    ax.set_ylim(0, 18)
    ax.legend()


def plot_harker(df, group_col, base, outdir):
    oxides = [c for c in MAJORS if c != "SiO2"]
    fig, axes = plt.subplots(3, 3, figsize=(10, 8.5))
    axes = axes.ravel()
    for ax, ox in zip(axes, oxides):
        for group, sub in df.groupby(group_col):
            ax.scatter(sub["SiO2"], sub[ox], s=30, edgecolor="k",
                       linewidth=0.4, label=group)
        ax.set_xlabel(r"SiO$_2$ (wt.%)")
        ax.set_ylabel(f"{ox} (wt.%)")
    axes[0].legend()
    fig.tight_layout()
    save_figure(fig, "Harker", outdir, base)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("excel")
    ap.add_argument("--output", default="output")
    ap.add_argument("--group-col", default="Group")
    ap.add_argument("--model", choices=["lebas", "middlemost"], default="lebas")
    ap.add_argument("--no-normalize", action="store_true")
    args = ap.parse_args()

    apply_style()
    df, cols = load_majors(args.excel)
    if args.group_col not in df.columns:
        sys.exit(f"group column '{args.group_col}' not found")
    if not args.no_normalize:
        df = normalize_anhydrous(df, cols)

    base = Path(args.excel).stem
    fig, ax = plt.subplots(figsize=(7, 6))
    plot_tas(ax, df, args.group_col, args.model)
    fig.tight_layout()
    save_figure(fig, "TAS", args.output, base)
    plt.close(fig)

    plot_harker(df, args.group_col, base, args.output)


if __name__ == "__main__":
    main()
