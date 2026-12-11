#!/usr/bin/env python3
"""Generate the atlas figures (v2) from the computed results."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np
import atlas

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "outputs")
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({
    "font.family": "DejaVu Serif", "font.size": 10, "axes.spines.top": False,
    "axes.spines.right": False, "figure.dpi": 150, "axes.grid": True,
    "grid.alpha": 0.25,
})
C = {"AWS": "#1b6ca8", "GCP": "#e07b39", "Azure": "#4c9f70"}

tr = atlas.build_training()
inf = atlas.build_inference()
car = atlas.build_carbon()

# --- Figure 1: training perf/$ (ResNet-50, all feasible) ---
d1 = tr[(tr.workload == "resnet50_train") & tr.feasible].copy()
d1["lab"] = d1["instance_name"] + " (" + d1["accelerator"] + "×" + d1["count"].astype(str) + ")"
d1 = d1.sort_values("ppd_norm")
fig, ax = plt.subplots(figsize=(6.6, 3.8))
ax.barh(d1["lab"], d1["ppd_norm"], color=[C[p] for p in d1["provider"]])
ax.set_xlabel("Normalized training performance per dollar (on-demand)")
for p, c in C.items(): ax.bar(0, 0, color=c, label=p)
ax.legend(frameon=False, fontsize=8, loc="lower right")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig1_ppd_train.png")); plt.close(fig)

# --- Figure 2: effective spot cost vs checkpoint interval ---
fig, ax = plt.subplots(figsize=(6.6, 3.8))
ks = np.linspace(0.1, 6.0, 200)
llm = tr[(tr.workload == "llm_pretrain") & tr.feasible]
for name in ["p5.48xlarge", "a3-highgpu-8g", "p4d.24xlarge"]:
    row = llm[llm.instance_name == name].iloc[0]
    costs = [row["spot_usd_h"] * atlas.spot_occupied_closed(row["t_train_h"], k) for k in ks]
    ax.plot(ks, costs, label=f'{name} ({row["accelerator"]}×{int(row["count"])})',
            color=C[row["provider"]])
kstar = atlas.kstar()
ax.axvline(kstar, color="grey", ls="--", lw=1)
ax.annotate(f"k* = {kstar:.2f} h", xy=(kstar, ax.get_ylim()[1]*0.9),
            xytext=(kstar+0.3, ax.get_ylim()[1]*0.9), fontsize=8)
ax.set_xlabel("Checkpoint interval k (hours)")
ax.set_ylabel("Effective spot cost per run (USD)")
ax.legend(frameon=False, fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig2_spot_cost.png")); plt.close(fig)

# --- Figure 3: Monte Carlo validation of the spot approximation ---
t_ref = atlas.WORKLOADS["llm_pretrain"]["ref_hours_8xh100"]; k = atlas.kstar()
samples = atlas.spot_occupied_mc_samples(t_ref, k)
closed = atlas.spot_occupied_closed(t_ref, k)
fig, ax = plt.subplots(figsize=(6.6, 3.8))
ax.hist(samples, bins=45, color="#8fb8d8", edgecolor="white")
ax.axvline(closed, color="#b5341d", lw=2,
           label=f"closed-form = {closed:.2f} h")
ax.axvline(np.mean(samples), color="#1b6ca8", lw=2, ls="--",
           label=f"simulation mean = {np.mean(samples):.2f} h")
ax.set_xlabel("Simulated occupied wall-clock time for a 24 h job (hours)")
ax.set_ylabel("Monte Carlo trials")
ax.set_title("")
ax.legend(frameon=False, fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig3_mc_validation.png")); plt.close(fig)

# --- Figure 4: inference queries-per-dollar vs latency index ---
fig, ax = plt.subplots(figsize=(6.6, 3.8))
for _, r in inf.iterrows():
    ax.scatter(r["latency_index"], r["queries_per_dollar"]/1e6, s=48,
               color=C[r["provider"]], zorder=3)
    dx, dy = {"AWS": (5, 4), "GCP": (5, -2), "Azure": (5, -11)}[r["provider"]]
    ax.annotate(f'{r["accelerator"]} ({r["provider"]})',
                (r["latency_index"], r["queries_per_dollar"]/1e6),
                fontsize=6.5, xytext=(dx, dy), textcoords="offset points")
ax.set_xlabel("Relative latency index (ordinal, lower is faster)")
ax.set_ylabel("Inference throughput per dollar\n(million queries per USD)")
for p, c in C.items(): ax.scatter([], [], color=c, label=p)
ax.legend(frameon=False, fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig4_inference_pareto.png")); plt.close(fig)

# --- Figure 5: cost vs carbon with sensitivity whiskers (ResNet-50) ---
fig, ax = plt.subplots(figsize=(6.6, 3.8))
tr_res = tr[(tr.workload == "resnet50_train") & tr.feasible][["instance_name", "cost_per_run"]]
m = car.merge(tr_res, on="instance_name")
for _, r in m.iterrows():
    yerr = [[r["kg_central"]-r["kg_lo"]], [r["kg_hi"]-r["kg_central"]]]
    ax.errorbar(r["cost_per_run"], r["kg_central"], yerr=yerr, fmt="o",
                color=C[r["provider"]], capsize=3, ms=6, zorder=3)
    ax.scatter(r["cost_per_run"], r["kg_lowcarbon"], marker="^",
               color=C[r["provider"]], s=42, zorder=3)
    ax.annotate(r["accelerator"], (r["cost_per_run"], r["kg_central"]),
                fontsize=6.5, xytext=(5, 3), textcoords="offset points")
ax.scatter([], [], marker="o", color="grey", label="default region (central ± sweep)")
ax.scatter([], [], marker="^", color="grey", label="low-carbon region")
ax.set_xlabel("Cost per run, on-demand (USD)")
ax.set_ylabel("Estimated emissions per run (kg CO2e)")
ax.legend(frameon=False, fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig5_cost_carbon.png")); plt.close(fig)

# --- Figure 6: pipeline architecture diagram ---
fig, ax = plt.subplots(figsize=(6.8, 3.4)); ax.axis("off")
ax.set_xlim(0, 10); ax.set_ylim(0, 6)
def box(x, y, w, h, text, fc):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.12",
                                linewidth=1, edgecolor="#333", facecolor=fc))
    ax.text(x+w/2, y+h/2, text, ha="center", va="center", fontsize=8.2, wrap=True)
def arrow(x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                 mutation_scale=12, color="#555", lw=1.2))
box(0.2, 4.4, 2.5, 1.3, "Public inputs\nMLPerf results,\npricing APIs,\ngrid carbon", "#dbeafe")
box(0.2, 0.5, 2.5, 1.3, "Normalization\naccelerator\nontology (CSV)", "#fde8d0")
box(3.6, 2.4, 2.4, 1.3, "Join on canonical\naccelerator;\nfeasibility gate", "#e5e7eb")
box(6.9, 4.3, 2.9, 1.3, "Metrics (Eqs 1-5)\nperf/$, spot MC,\ninference, carbon", "#d1fae5")
box(6.9, 0.5, 2.9, 1.3, "Outputs\ntables, figures,\ndecision + baselines", "#ede9fe")
arrow(2.7, 5.0, 3.7, 3.5); arrow(2.7, 1.1, 3.7, 2.7)
arrow(6.0, 3.1, 6.9, 4.9); arrow(8.35, 4.3, 8.35, 1.8)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig6_architecture.png"), dpi=170,
                                bbox_inches="tight"); plt.close(fig)

print("Wrote figures 1-6 to outputs/")
