# -*- coding: utf-8 -*-
"""Generate the three 600-dpi manuscript figures for the CBS work-accident
measurement audit (B-42). All plotted values come from the stage-2 panels."""
import csv
import hashlib
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"C:\Users\ThinkBook\Desktop\MyAIWork"
S2 = os.path.join(ROOT, "论文流水线", "阶段2-B-工作事故调查测量审计")
S3 = os.path.join(ROOT, "论文流水线", "阶段3-B-工作事故调查测量审计")
FIG = os.path.join(S3, "figures")
os.makedirs(FIG, exist_ok=True)


def rd(name):
    return list(csv.DictReader(open(os.path.join(S2, name), encoding="utf-8-sig")))


annual = rd("employee_annual_panel.csv")
abs4 = rd("absence4d_annual_panel.csv")
supp = rd("suppression_panel.csv")

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 7.6, "axes.titlesize": 8.2,
    "axes.labelsize": 7.6, "xtick.labelsize": 6.6, "ytick.labelsize": 6.6,
    "legend.fontsize": 6.2, "axes.linewidth": 0.7, "savefig.dpi": 600,
    "figure.dpi": 600,
})
C_BLUE = "#0072B2"
C_ORANGE = "#D55E00"
C_GREEN = "#009E73"
C_PURPLE = "#CC79A7"
C_GREY = "#555555"


def save(fig, stem):
    png = os.path.join(FIG, stem + ".png")
    tif = os.path.join(FIG, stem + ".tif")
    fig.savefig(png, dpi=600, bbox_inches="tight", facecolor="white")
    fig.savefig(tif, dpi=600, bbox_inches="tight", facecolor="white",
                pil_kwargs={"compression": "tiff_lzw"})
    plt.close(fig)
    return png, tif


sources = {}

# ------------------------------------------------------------------ Figure 1
years = [int(r["year"]) for r in annual]
tot = [float(r["total"]) for r in annual]
lo = [float(r["total_lo"]) for r in annual]
hi = [float(r["total_hi"]) for r in annual]
no_abs = [float(r["no_absence"]) for r in annual]
one_plus = [float(r["one_day_plus"]) for r in annual]
four_plus = [float(r["four_day_plus"]) for r in annual]

fig, axes = plt.subplots(1, 2, figsize=(6.7, 2.55))
ax = axes[0]
ax.axvspan(2019.5, 2020.5, color="#EFEFEF", zorder=0)
ax.axvspan(2023.5, 2025.6, color="#F7ECEF", zorder=0)
ax.axvline(2014.5, color=C_GREY, lw=0.8, ls=(0, (3, 2)), zorder=1)
ax.axvline(2021.5, color=C_GREY, lw=0.8, ls=(0, (3, 2)), zorder=1)
ax.fill_between(years, lo, hi, color=C_BLUE, alpha=0.18, lw=0, zorder=2)
ax.plot(years, tot, color=C_BLUE, lw=1.5, marker="o", ms=2.6, zorder=3)
ax.set_title("A  Total proportion, 95% CI", loc="left", fontweight="bold")
ax.set_xlabel("Year")
ax.set_ylabel("Employees with a work accident (%)")
ax.set_xlim(2013.5, 2025.8)
ax.set_ylim(2.0, 3.9)
ax.set_xticks(list(range(2014, 2026, 2)))
ax.spines[["top", "right"]].set_visible(False)
ax.annotate("3.4", (2014, 3.4), textcoords="offset points", xytext=(8, 5), fontsize=6.0)
ax.annotate("2.5", (2025, 2.5), textcoords="offset points", xytext=(-2, 8), ha="right",
            fontsize=6.0, color=C_BLUE, fontweight="bold")
ax.text(2014.0, 3.82, "2015 measurement step", fontsize=5.0, color=C_GREY, va="top")
ax.text(2021.7, 3.82, "2022 NEA redesign", fontsize=5.0, color=C_GREY, va="top")
ax.text(2020.0, 2.06, "2020", fontsize=5.0, color=C_GREY, ha="center")
ax.text(2024.8, 2.06, "2024-25", fontsize=5.0, color="#8A4A5C", ha="center")

ax = axes[1]
ax.plot(years, four_plus, color=C_ORANGE, lw=1.4, marker="o", ms=2.4, label="4 days or more")
ax.plot(years, one_plus, color=C_BLUE, lw=1.4, marker="s", ms=2.2, label="1 day or more")
ax.plot(years, no_abs, color=C_GREEN, lw=1.4, marker="^", ms=2.4, label="No absence")
ax.set_title("B  Components", loc="left", fontweight="bold")
ax.set_xlabel("Year")
ax.set_ylabel("Proportion (%)")
ax.set_xlim(2013.5, 2025.8)
ax.set_ylim(0.6, 2.25)
ax.set_xticks(list(range(2014, 2026, 2)))
ax.spines[["top", "right"]].set_visible(False)
ax.legend(loc="upper right", frameon=False, ncol=3, handlelength=1.6, columnspacing=1.0)
fig.tight_layout(w_pad=1.2)
save(fig, "Figure1")
src1 = os.path.join(FIG, "Figure1_source.csv")
with open(src1, "w", encoding="utf-8", newline="") as fh:
    wr = csv.writer(fh)
    wr.writerow(["year", "total", "total_lo", "total_hi", "no_absence", "one_day_plus", "four_day_plus"])
    for r in annual:
        wr.writerow([r["year"], r["total"], r["total_lo"], r["total_hi"],
                     r["no_absence"], r["one_day_plus"], r["four_day_plus"]])
sources["Figure1"] = {"source_csv": "Figure1_source.csv", "n_rows": len(annual),
                      "caption_hint": "Employee work-accident proportion 2014-2025 with 95% CI and components."}

# ------------------------------------------------------------------ Figure 2
a4 = {int(r["year"]): r for r in abs4}
ay = sorted(a4)
c = [float(a4[y]["total"]) for y in ay]
clo = [float(a4[y]["total_lo"]) for y in ay]
chi = [float(a4[y]["total_hi"]) for y in ay]
share = [float(r["four_day_share_of_total_pct"]) for r in annual]

fig, axes = plt.subplots(1, 2, figsize=(6.7, 2.45))
ax = axes[0]
ax.axvspan(2019.5, 2020.5, color="#EFEFEF", zorder=0)
ax.axvline(2014.5, color=C_GREY, lw=0.8, ls=(0, (3, 2)), zorder=1)
ax.fill_between(ay, clo, chi, color=C_ORANGE, alpha=0.18, lw=0, zorder=2)
ax.plot(ay, c, color=C_ORANGE, lw=1.5, marker="o", ms=2.6, zorder=3)
ax.set_title("A  Accidents with 4+ days of absence", loc="left", fontweight="bold")
ax.set_xlabel("Year")
ax.set_ylabel("Accidents (thousands)")
ax.set_xlim(2013.5, 2024.8)
ax.set_ylim(55, 108)
ax.set_xticks(list(range(2014, 2025, 2)))
ax.spines[["top", "right"]].set_visible(False)
ax.annotate("88", (2014, 88), textcoords="offset points", xytext=(2, 7), fontsize=6.0)
ax.annotate("93", (2019, 93), textcoords="offset points", xytext=(0, 7), fontsize=6.0)
ax.annotate("77", (2020, 77), textcoords="offset points", xytext=(4, -12), fontsize=6.0, color=C_ORANGE)
ax.annotate("85", (2024, 85), textcoords="offset points", xytext=(-2, 8), ha="right", fontsize=6.0,
            color=C_ORANGE, fontweight="bold")

ax = axes[1]
ax.plot(years, share, color=C_PURPLE, lw=1.5, marker="o", ms=2.6)
ax.set_title("B  Share of all accidents with 4+ days (%)", loc="left", fontweight="bold")
ax.set_xlabel("Year")
ax.set_ylabel("Share of all accidents (%)")
ax.set_xlim(2013.5, 2025.8)
ax.set_ylim(28, 41)
ax.set_xticks(list(range(2014, 2026, 2)))
ax.spines[["top", "right"]].set_visible(False)
ax.annotate("32.35", (2014, 32.35), textcoords="offset points", xytext=(2, 7), fontsize=5.6)
ax.annotate("30.0", (2015, 30.0), textcoords="offset points", xytext=(2, -12), fontsize=5.6)
ax.annotate("38.46", (2022, 38.46), textcoords="offset points", xytext=(0, 7), fontsize=5.6)
ax.annotate("36.0", (2025, 36.0), textcoords="offset points", xytext=(-6, 12), ha="right",
            fontsize=5.6, color=C_PURPLE, fontweight="bold")
fig.tight_layout(w_pad=1.2)
save(fig, "Figure2")
src2 = os.path.join(FIG, "Figure2_source.csv")
with open(src2, "w", encoding="utf-8", newline="") as fh:
    wr = csv.writer(fh)
    wr.writerow(["year", "four_day_count_k", "count_lo", "count_hi", "four_day_share_pct"])
    sh = dict(zip(years, share))
    for y in ay:
        wr.writerow([y, a4[y]["total"], a4[y]["total_lo"], a4[y]["total_hi"], sh.get(y, "")])
sources["Figure2"] = {"source_csv": "Figure2_source.csv", "n_rows": len(ay),
                      "caption_hint": "Count of accidents with 4+ days of absence 2014-2024 with 95% CI and share of total 2014-2025."}

# ------------------------------------------------------------------ Figure 3
tables = ["83158NED", "84433NED", "83052NED", "85568NED", "84030NED", "84031NED", "83731NED", "83732NED"]
labels = ["83158NED industry", "84433NED occupation", "83052NED sex x age", "85568NED origin/hours",
          "84030NED 4+ day", "84031NED firm size", "83731NED self-employed", "83732NED self-empl. type"]
yrs = list(range(2014, 2026))
mat = np.full((len(tables), len(yrs)), np.nan)
for r in supp:
    if r["table"] in tables and int(r["year"]) in yrs:
        mat[tables.index(r["table"]), yrs.index(int(r["year"]))] = float(r["n_missing"])

fig, ax = plt.subplots(figsize=(6.7, 2.9))
cmap = matplotlib.colormaps["OrRd"].copy()
cmap.set_bad(color="#F2F2F2")
im = ax.imshow(np.ma.masked_invalid(mat), cmap=cmap, vmin=0, vmax=22, aspect="auto")
ax.set_xticks(range(len(yrs)))
ax.set_xticklabels([str(y) for y in yrs], rotation=0)
ax.set_yticks(range(len(tables)))
ax.set_yticklabels(labels)
ax.set_title("Missing / suppressed cells by table and year", loc="left", fontweight="bold")
ax.tick_params(length=0)
for i in range(len(tables)):
    for j in range(len(yrs)):
        v = mat[i, j]
        if np.isnan(v):
            ax.text(j, i, "-", ha="center", va="center", fontsize=5.6, color="#999999")
        else:
            ax.text(j, i, f"{int(v)}", ha="center", va="center", fontsize=5.6,
                    color="white" if v >= 12 else "#222222")
ax.set_xticks(np.arange(-0.5, len(yrs), 1), minor=True)
ax.set_yticks(np.arange(-0.5, len(tables), 1), minor=True)
ax.grid(which="minor", color="white", linewidth=0.8)
cb = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.02)
cb.set_label("Suppressed cells (n)", fontsize=6.2)
cb.ax.tick_params(labelsize=5.8)
ax.set_xlabel("Year")
fig.tight_layout()
save(fig, "Figure3")
src3 = os.path.join(FIG, "Figure3_source.csv")
with open(src3, "w", encoding="utf-8", newline="") as fh:
    wr = csv.writer(fh)
    wr.writerow(["table", "year", "n_missing", "n_cells"])
    for r in supp:
        if r["table"] in tables:
            wr.writerow([r["table"], r["year"], r["n_missing"], r["n_cells"]])
sources["Figure3"] = {"source_csv": "Figure3_source.csv",
                      "n_rows": sum(1 for r in supp if r["table"] in tables),
                      "caption_hint": "Heat map of suppressed cells by table and year (8 CBS StatLine tables)."}

manifest = {"generated_at": "2026-12-27", "dpi": 600, "figures": {}}
for stem in ["Figure1", "Figure2", "Figure3"]:
    entry = sources[stem]
    entry["png_sha256"] = hashlib.sha256(open(os.path.join(FIG, stem + ".png"), "rb").read()).hexdigest()
    entry["tif_sha256"] = hashlib.sha256(open(os.path.join(FIG, stem + ".tif"), "rb").read()).hexdigest()
    entry["source_csv_sha256"] = hashlib.sha256(open(os.path.join(FIG, stem + "_source.csv"), "rb").read()).hexdigest()
    manifest["figures"][stem] = entry
json.dump(manifest, open(os.path.join(FIG, "figure_sources.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)
print("figures written:", sorted(os.listdir(FIG)))

