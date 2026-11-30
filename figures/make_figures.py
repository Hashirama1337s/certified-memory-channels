#!/usr/bin/env python
"""make_figures.py -- draw the front-page figure from files this repository ships (no number is typed into a plot).

  window_widths.svg   for each of the fifteen points, the width of our certified window (ceiling minus floor) and,
                      where we evaluated one, the width of the published proven range we compared with; log scale

Sources (every plotted number is parsed from these files):
  floors    the line "CERTIFIED LOWER ENDPOINT" of transcripts/run_atlas2/lb_*.log (twelve points) and
            transcripts/run_atlas1/lb_dec.log, lb_rllbsc05.log, lb_rllbsc11.log (three points)
  ceilings  the line "CERTIFIED: C <=" of transcripts/run_atlas6/ver_*.log (dicode eps = 1/10: the order-11 log)
  published bars/BAR-ATLAS2.md item P2 (six points), bars/RESULT-ATLAS1.md item P1 (three points) and
            notes/PRIOR-ART-ATLAS.md, line "Grid (computed) eps" (dicode eps = 0.1)

usage (from anywhere):  python figures/make_figures.py        writes the SVG next to this script
Requires matplotlib. Paths are resolved relative to this file.
"""
import logging
import os
import re
from decimal import Decimal, ROUND_CEILING
from fractions import Fraction

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)   # a missing fallback font is not an error
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BG, BORDER, GRID, TICK, TEXT = "#1c2026", "#2f353d", "#22272e", "#9aa4ae", "#e8edf2"
C1, C2 = "#3987e5", "#d95926"
plt.rcParams.update({"svg.fonttype": "none", "svg.hashsalt": "certified-memory-channels",
                     "font.family": ["Segoe UI", "Helvetica", "Arial", "sans-serif"],
                     "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG, "axes.edgecolor": BORDER,
                     "axes.labelcolor": TEXT, "text.color": TEXT, "xtick.color": TICK, "ytick.color": TICK,
                     "grid.color": GRID, "grid.linewidth": 0.8, "axes.titlecolor": TEXT, "font.size": 11})

# the fifteen points, in the order of the README results table: (channel key, parameter as in the file names)
POINTS = [("dec", "1-10"), ("dec", "1-4"), ("dec", "1-2"), ("dec", "3-4"), ("dec", "9-10"),
          ("rllbec", "1-10"), ("rllbec", "1-4"), ("rllbec", "1-2"), ("rllbec", "3-4"), ("rllbec", "9-10"),
          ("rllbsc", "1-100"), ("rllbsc", "1-20"), ("rllbsc", "11-100"), ("rllbsc", "1-5"), ("rllbsc", "3-10")]
NAMES = {"dec": ("dicode erasure", "ε"), "rllbec": ("no-two-ones erasure", "ε"), "rllbsc": ("no-two-ones flip", "p")}
# floors that the run_atlas2 transcripts do not hold, and the run_atlas1 file that does
ATLAS1_FLOOR = {("dec", "1-2"): "lb_dec.log", ("rllbsc", "1-20"): "lb_rllbsc05.log",
                ("rllbsc", "11-100"): "lb_rllbsc11.log"}


def rd(rel):
    return open(os.path.join(ROOT, rel), encoding="utf-8").read()


def one(pattern, text, what):
    m = re.findall(pattern, text)
    if len(m) != 1:
        raise SystemExit("expected exactly one match for %s, found %d" % (what, len(m)))
    return m[0]


def floor_of(ch, par):
    rel = ("transcripts/run_atlas1/" + ATLAS1_FLOOR[(ch, par)] if (ch, par) in ATLAS1_FLOOR
           else "transcripts/run_atlas2/lb_%s_%s.log" % (ch, par))
    return Decimal(one(r"CERTIFIED LOWER ENDPOINT: ([0-9.]+)", rd(rel), rel))


def ceiling_of(ch, par):
    order = "11" if (ch, par) == ("dec", "1-10") else ("10" if ch == "dec" else "12")
    rel = "transcripts/run_atlas6/ver_%s_%s_k%s.log" % (ch, par, order)
    return Decimal(one(r"CERTIFIED: C <= ([0-9.]+)", rd(rel), rel)), int(order)


def published():
    """(channel, parameter) -> (published floor, published ceiling), as evaluated in the shipped notes."""
    out = {}
    p2 = rd("bars/BAR-ATLAS2.md")
    p2 = p2[p2.index("- P2 (published comparison"):p2.index("- P3:")]
    for ch, a, b, lo, hi in re.findall(r"(rllbec|rllbsc|dec) (\d+)/(\d+): floor > ([0-9.]+)[^,]*, ceiling < ([0-9.]+)", p2):
        out[(ch, "%s-%s" % (a, b))] = (Decimal(lo), Decimal(hi))
    p1 = one(r"\| P1 \| ([^|]+) \|", rd("bars/RESULT-ATLAS1.md"), "RESULT-ATLAS1 P1")
    keys = {"dec": ("dec", "1-2"), "rllbec": ("rllbec", "1-2"), "rllbsc 1/20": ("rllbsc", "1-20")}
    for label, lo, hi in re.findall(r"(dec|rllbec|rllbsc 1/20): [0-9.]+ > ([0-9.]+), [0-9.]+ < ([0-9.]+)", p1):
        out[keys[label]] = (Decimal(lo), Decimal(hi))
    g = one(r"Grid \(computed\) eps: Thm 10 LB / Thm 9 UB: 0\.1 ([0-9.]+) / ([0-9.]+);", rd("notes/PRIOR-ART-ATLAS.md"),
            "PRIOR-ART-ATLAS grid line")
    out[("dec", "1-10")] = (Decimal(g[0]), Decimal(g[1]))
    if len(out) != 10:
        raise SystemExit("expected ten published ranges, parsed %d" % len(out))
    return out


def up2(x):
    """x rounded up to two significant digits, as a short label."""
    e = x.adjusted()
    q = Decimal(1).scaleb(e - 1)
    v = (x / q).to_integral_value(rounding=ROUND_CEILING) * q
    return ("%.1e" % v).replace("e-0", "e-").replace("e+00", "") if e < -3 else str(v.normalize())


def save(fig, name):
    fig.patch.set_edgecolor(BORDER); fig.patch.set_linewidth(2)
    fig.savefig(os.path.join(HERE, name), format="svg", metadata={"Date": None})
    plt.close(fig)
    print("wrote figures/" + name)


def fig_widths():
    pub = published()
    rows = []
    for ch, par in POINTS:
        lo = floor_of(ch, par)
        hi, k = ceiling_of(ch, par)
        if not lo < hi:
            raise SystemExit("floor not below ceiling at %s %s" % (ch, par))
        a, b = par.split("-")
        rows.append((ch, float(Fraction(int(a), int(b))), hi - lo, pub.get((ch, par))))
    # one blank row between channel families
    ys, y, last = [], 0, None
    for r in rows:
        if last is not None and r[0] != last:
            y += 0.8
        ys.append(y); y += 1; last = r[0]

    fig, ax = plt.subplots(figsize=(9, 6.4))
    ax.set_xscale("log")
    ax.set_xlim(3e-14, 0.3)
    for (ch, v, w, p), yy in zip(rows, ys):
        if p is not None:
            pw = p[1] - p[0]
            ax.plot([float(w), float(pw)], [yy, yy], color="#5b636c", lw=1, zorder=1)
            ax.plot(float(pw), yy, "s", ms=8, color=C2, zorder=3)
        ax.plot(float(w), yy, "o", ms=8, color=C1, zorder=4)
    # direct labels: the narrowest window, and the widest published range
    i_min = min(range(len(rows)), key=lambda i: rows[i][2])
    ax.annotate(up2(rows[i_min][2]), (float(rows[i_min][2]), ys[i_min]), xytext=(-9, 0),
                textcoords="offset points", ha="right", va="center", color=C1, fontsize=10)
    labels = []
    for ch, v, w, p in rows:
        nm, sym = NAMES[ch]
        labels.append("%s = %s" % (sym, ("%g" % v)))
    ax.set_yticks(ys); ax.set_yticklabels(labels, fontsize=10)
    # family names, written above each block
    starts = {}
    for (ch, *_), yy in zip(rows, ys):
        starts.setdefault(ch, yy)
    for ch, yy in starts.items():
        ax.text(3.6e-14, yy - 0.62, NAMES[ch][0], color=TEXT, fontsize=10.5, fontweight="bold", va="center")
    ax.set_ylim(ys[-1] + 0.8, -1.2)
    ax.set_xlabel("width of the range that traps the capacity (bits per channel use, log scale)")
    ax.grid(True, axis="x", which="major")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)
    h1 = ax.plot([], [], "o", ms=8, color=C1, label="our certified window (ceiling minus floor)")[0]
    h2 = ax.plot([], [], "s", ms=8, color=C2, label="published proven range we compared with")[0]
    leg = ax.legend(handles=[h1, h2], loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, frameon=False, fontsize=10)
    for t in leg.get_texts():
        t.set_color(TEXT)
    fig.tight_layout()
    save(fig, "window_widths.svg")
    for (ch, v, w, p), yy in zip(rows, ys):
        print("%-7s %-6g ours %s  published %s" % (ch, v, up2(w), up2(p[1] - p[0]) if p else "-"))


if __name__ == "__main__":
    fig_widths()
