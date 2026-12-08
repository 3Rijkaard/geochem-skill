"""Sr-Nd and Pb-Pb isotope diagrams with optional age corrections.

Usage:
  python plot_isotope.py <excel> --diagram srnd [--age-col Age_Ma] ...
For age correction, Sm, Nd (ppm) needed for epsilon-Nd; Rb, Sr (ppm)
needed for initial 87Sr/86Sr. Values without age stay measured.
"""
import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from geochem_style import apply_style, save_figure

LAMBDA_SM = 6.54e-12   # 1/yr
LAMBDA_RB = 1.42e-11   # 1/yr
CHUR_ND = 0.512638
CHUR_SM_ND = 0.1967
DM_ND = 0.51315


def eps_nd(nd, sm, nd_ppm, age_ma):
    t = age_ma * 1e6
    sm_nd = 0.6046 * sm / nd_ppm
    chur_t = CHUR_ND - CHUR_SM_ND * (np.exp(LAMBDA_SM * t) - 1)
    nd_i = nd - sm_nd * (np.exp(LAMBDA_SM * t) - 1)
    return (nd_i / chur_t - 1) * 1e4, nd_i


def sr_initial(sr, rb, sr_ppm, age_ma):
    t = age_ma * 1e6
    rb_sr = 2.8936 * rb / sr_ppm
    return sr - rb_sr * (np.exp(LAMBDA_RB * t) - 1)


def plot_srnd(df, args):
    if not {"87Sr/86Sr", "143Nd/144Nd"}.issubset(df.columns):
        sys.exit("87Sr/86Sr and 143Nd/144Nd columns required")
    fig, ax = plt.subplots(figsize=(7, 6))
    ax.axhline(CHUR_ND, color="0.4", lw=0.8, ls="--", zorder=0)
    ax.axhline(DM_ND, color="0.6", lw=0.8, ls=":", zorder=0)
    ax.text(0.7020, CHUR_ND + 0.00005, "CHUR", fontsize=8, color="0.3")
    ax.text(0.7020, DM_ND + 0.00005, "DM", fontsize=8, color="0.3")

    age = df[args.age_col] if args.age_col and args.age_col in df.columns else None
    for group, sub in df.groupby(args.group_col):
        x = sub["87Sr/86Sr"].to_numpy(float)
        y = sub["143Nd/144Nd"].to_numpy(float)
        if age is not None and {"Sm", "Nd", "Rb", "Sr"}.issubset(df.columns):
            a = age.loc[sub.index].to_numpy(float)
            x = np.array([sr_initial(*v) for v in zip(x, sub["Rb"], sub["Sr"], a)])
            _, y = np.array([eps_nd(*v) for v in zip(y, sub["Sm"], sub["Nd"], a)])[:, :2].T
            tag = " (initial)"
        else:
            tag = ""
        ax.scatter(x, y, s=45, edgecolor="k", linewidth=0.5,
                   label=f"{group}{tag}", zorder=3)
    ax.set_xlabel(r"$^{87}$Sr/$^{86}$Sr")
    ax.set_ylabel(r"$^{143}$Nd/$^{144}$Nd")
    ax.legend()
    fig.tight_layout()
    save_figure(fig, "SrNd", args.output, Path(args.excel).stem)


def plot_pbpb(df, args):
    if not {"206Pb/204Pb", "207Pb/204Pb"}.issubset(df.columns):
        sys.exit("206Pb/204Pb and 207Pb/204Pb columns required")
    fig, ax = plt.subplots(figsize=(7, 6))
    x = df["206Pb/204Pb"]
    ax.plot([15.5, 20.5], [0.1084 * 15.5 + 13.491, 0.1084 * 20.5 + 13.491],
            color="0.4", lw=0.8, ls="--", zorder=0)
    ax.text(15.7, 0.1084 * 15.7 + 13.491 + 0.06, "NHRL", fontsize=8, color="0.3")
    for group, sub in df.groupby(args.group_col):
        ax.scatter(sub["206Pb/204Pb"], sub["207Pb/204Pb"], s=45,
                   edgecolor="k", linewidth=0.5, label=group, zorder=3)
    ax.set_xlabel(r"$^{206}$Pb/$^{204}$Pb")
    ax.set_ylabel(r"$^{207}$Pb/$^{204}$Pb")
    ax.legend()
    fig.tight_layout()
    save_figure(fig, "PbPb", args.output, Path(args.excel).stem)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("excel")
    ap.add_argument("--diagram", choices=["srnd", "pbpb"], required=True)
    ap.add_argument("--group-col", default="Group")
    ap.add_argument("--age-col", default=None)
    ap.add_argument("--output", default="output")
    args = ap.parse_args()

    apply_style()
    df = pd.read_excel(args.excel)
    if args.group_col not in df.columns:
        sys.exit(f"group column '{args.group_col}' not found")
    if args.diagram == "srnd":
        plot_srnd(df, args)
    else:
        plot_pbpb(df, args)


if __name__ == "__main__":
    main()
