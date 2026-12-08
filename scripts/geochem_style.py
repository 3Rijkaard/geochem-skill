"""Shared matplotlib style and export helpers for geochem plots."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

SERIF_FONTS = ["Times New Roman", "STIXGeneral", "DejaVu Serif"]


def apply_style():
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": SERIF_FONTS,
        "mathtext.fontset": "stix",
        "axes.linewidth": 0.8,
        "axes.labelsize": 10,
        "axes.titlesize": 11,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "legend.fontsize": 8,
        "legend.frameon": False,
        "figure.dpi": 120,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
    })


def save_figure(fig, name, outdir, base):
    """Export <name>_<base>.png (300 dpi) and .pdf into outdir."""
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    for ext in ("png", "pdf"):
        path = outdir / f"{name}_{base}.{ext}"
        fig.savefig(path)
        print(f"saved: {path}")
