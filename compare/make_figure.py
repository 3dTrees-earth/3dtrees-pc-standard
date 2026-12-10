"""Speed figure for REPORT.md: run time and peak memory, 1.2.1 (R) vs Python port.

Usage: python compare/make_figure.py WORKDIR OUT.png case1 label1 case2 label2 ...
Cases without an R result (R failed) are drawn with an annotation instead of a bar.
"""
from __future__ import annotations

import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

R_COLOR = "#eb6834"   # categorical slot 2 (validated pair, light mode)
PY_COLOR = "#2a78d6"  # categorical slot 1
INK = "#2b2b29"
MUTED = "#73726c"


def load(workdir, case):
    return json.load(open(os.path.join(workdir, case, "result.json")))


def main():
    workdir, out = sys.argv[1], sys.argv[2]
    pairs = list(zip(sys.argv[3::2], sys.argv[4::2]))
    rows = []
    for case, label in pairs:
        d = load(workdir, case)
        r, p = d.get("r") or {}, d.get("py") or {}
        rows.append((label, r if r.get("rc") == 0 else None, p, r))
    fig, axes = plt.subplots(1, 2, figsize=(11, 0.9 + 0.75 * len(rows)), dpi=150)
    for ax, key, title, unit in ((axes[0], "wall_s", "Run time", "minutes"), (axes[1], "peak_mb", "Peak memory (RSS)", "GB")):
        scale = 60.0 if key == "wall_s" else 1024.0
        ys = range(len(rows))
        vmax = max([(r or {}).get(key) or 0 for _, r, _, _ in rows] + [p.get(key) or 0 for _, _, p, _ in rows]) / scale
        for i, (label, r, p, rraw) in enumerate(rows):
            y = len(rows) - 1 - i
            pv = (p.get(key) or 0) / scale
            ax.barh(y - 0.18, pv, height=0.32, color=PY_COLOR, edgecolor="white", linewidth=1)
            ax.text(pv + vmax * 0.01, y - 0.18, f"{pv:.1f}", va="center", fontsize=8, color=INK)
            if r is not None:
                rv = (r.get(key) or 0) / scale
                ax.barh(y + 0.18, rv, height=0.32, color=R_COLOR, edgecolor="white", linewidth=1)
                ax.text(rv + vmax * 0.01, y + 0.18, f"{rv:.1f}", va="center", fontsize=8, color=INK)
            else:
                ax.text(vmax * 0.01, y + 0.18, "1.2.1 failed: " + (rraw.get("note") or "out of memory"),
                        va="center", fontsize=8, color=MUTED)
        ax.set_yticks(list(range(len(rows))))
        ax.set_yticklabels([lab for lab, *_ in rows][::-1], fontsize=9, color=INK)
        ax.set_title(f"{title} ({unit})", fontsize=10, color=INK, loc="left")
        ax.set_xlim(0, vmax * 1.18 if vmax else 1)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color(MUTED)
        ax.tick_params(axis="x", colors=MUTED, labelsize=8)
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="x", color="#e5e4df", linewidth=0.6)
        ax.set_axisbelow(True)
    handles = [plt.Rectangle((0, 0), 1, 1, color=R_COLOR), plt.Rectangle((0, 0), 1, 1, color=PY_COLOR)]
    fig.legend(handles, ["1.2.1 (R, Docker)", "Python port (Docker)"], loc="upper right", ncol=2, frameon=False, fontsize=9)
    fig.suptitle("Standardization 1.2.1 vs Python port, --cpus 10, same --memory", x=0.01, ha="left", fontsize=11, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(out)


if __name__ == "__main__":
    main()
