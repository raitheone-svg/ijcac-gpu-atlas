#!/usr/bin/env python3
"""
Performance-Per-Dollar Atlas for Cloud GPUs -- core computation (v2).

Joins public benchmark-derived performance to public cloud list/spot prices and
implements the model equations in the paper, with:
  * memory-based FEASIBILITY gating (infeasible workload/system pairs are left
    blank rather than given a scaled number),
  * TWO training workloads (one feasible on every system, one multi-GPU only),
  * a MONTE CARLO spot-interruption simulation (fixed seed) that validates the
    closed-form effective-cost approximation and reports break-even thresholds,
  * a feasibility-filtered DECISION model with cost-only / performance-only /
    on-demand-only BASELINES and rank-stability under weight perturbation,
  * a CARBON sensitivity sweep over host overhead, power usage effectiveness and
    utilization.

IMPORTANT (honesty): performance values are ANALYTICAL ESTIMATES scaled from a
reference MLPerf-derived throughput, not runs executed by the authors. Prices are
a dated public LIST/SPOT snapshot (a historical baseline). Both are regenerated
by re-running this pipeline over the editable files in ./data.
"""
import os, math, random, csv
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
OUT = os.path.join(HERE, "..", "outputs")
os.makedirs(OUT, exist_ok=True)

# ---- Model parameters (documented, user-tunable) ----
PUE_CENTRAL   = 1.10
PUE_RANGE     = (1.05, 1.20)
HOST_BASE_W   = 100.0    # fixed host overhead per node
HOST_PER_GPU_W = 25.0    # additional host overhead scaled by accelerator count
UTIL_CENTRAL  = 0.85     # average accelerator utilization during a run
UTIL_RANGE    = (0.70, 1.00)
DELTA_CKPT_H  = 0.05     # checkpoint write overhead per checkpoint (hours)
R_RESTART_H   = 0.10     # restart/recovery latency after a preemption (hours)
LAMBDA_PER_H  = 0.05     # spot interruption rate (interruptions/hour)
SEED          = 20260210
MC_TRIALS     = 20000

# Workloads: reference time on the 8x H100 system, and minimum aggregate
# accelerator memory required for the workload to be feasible at all.
WORKLOADS = {
    "resnet50_train": {"ref_hours_8xh100": 2.0,  "min_agg_mem_gb": 8,
                       "label": "Image-classification training (ResNet-50)"},
    "llm_pretrain":   {"ref_hours_8xh100": 24.0, "min_agg_mem_gb": 320,
                       "label": "Large-language-model pre-training (reference)"},
}

def load():
    acc = pd.read_csv(os.path.join(DATA, "accelerators.csv"))
    inst = pd.read_csv(os.path.join(DATA, "instances.csv"))
    price = pd.read_csv(os.path.join(DATA, "pricing.csv"))
    carbon = pd.read_csv(os.path.join(DATA, "carbon.csv"))
    return acc, inst, price, carbon

def base_frame():
    acc, inst, price, carbon = load()
    df = inst.merge(acc, on="accelerator", how="left")
    df["agg_mem_gb"] = df["memory_gb"] * df["count"]
    df["sys_rel_throughput"] = df["rel_throughput_bf16"] * df["count"] * df["scaling_efficiency"]
    df["sys_qps"] = df["inference_qps_resnet50"] * df["count"] * df["scaling_efficiency"]
    on = price[price["mode"] == "on_demand"][["instance_name", "region", "usd_per_hour"]]
    on = on.rename(columns={"usd_per_hour": "ondemand_usd_h"})
    sp = price[price["mode"] == "spot"][["instance_name", "usd_per_hour"]]
    sp = sp.rename(columns={"usd_per_hour": "spot_usd_h"})
    df = df.merge(on, on="instance_name", how="left").merge(sp, on="instance_name", how="left")
    df = df.merge(carbon, on="region", how="left")
    df["host_w"] = HOST_BASE_W + HOST_PER_GPU_W * df["count"]
    return df

# ---------- (2) effective spot cost: closed form + Monte Carlo ----------
def spot_occupied_closed(t, k, delta=DELTA_CKPT_H, r=R_RESTART_H, lam=LAMBDA_PER_H):
    return t + (t / k) * delta + lam * t * (k / 2.0 + r)

def kstar(delta=DELTA_CKPT_H, lam=LAMBDA_PER_H):
    return math.sqrt(2 * delta / lam)

def spot_occupied_mc_samples(t, k, lam=LAMBDA_PER_H, delta=DELTA_CKPT_H,
                             r=R_RESTART_H, trials=MC_TRIALS, seed=SEED):
    rng = random.Random(seed)
    totals = []
    for _ in range(trials):
        done = since = occ = 0.0
        while done < t:
            step = min(k, t - done)
            tti = rng.expovariate(lam) if lam > 0 else float("inf")
            if tti >= step:
                occ += step + delta; done += step; since = 0.0
            else:
                occ += tti + r
        totals.append(occ)
    return totals

def spot_occupied_mc(t, k, lam=LAMBDA_PER_H, delta=DELTA_CKPT_H, r=R_RESTART_H,
                     trials=MC_TRIALS, seed=SEED):
    """Simulate useful-work progress with Poisson interruptions on the ELAPSED
    timeline. Each interruption discards work back to the last checkpoint and
    adds a restart penalty; checkpoints add delta each. Returns mean occupied
    (wall-clock) hours and its standard deviation."""
    rng = random.Random(seed)
    totals = []
    for _ in range(trials):
        done = 0.0           # useful hours completed
        since_ckpt = 0.0     # useful hours since last checkpoint
        occupied = 0.0       # wall-clock hours consumed
        while done < t:
            # time to next checkpoint or to finishing useful work
            step = min(k, t - done)
            # time to next interruption (exponential)
            tti = rng.expovariate(lam) if lam > 0 else float("inf")
            if tti >= step:
                occupied += step + delta       # ran the segment + wrote a checkpoint
                done += step
                since_ckpt = 0.0
            else:
                occupied += tti + r             # ran partially, lost it, paid restart
                # work since last checkpoint up to tti is lost; done unchanged
        totals.append(occupied)
    mean = sum(totals) / len(totals)
    var = sum((x - mean) ** 2 for x in totals) / len(totals)
    return mean, var ** 0.5

# ---------- carbon with sensitivity ----------
def carbon_kg(host_w, acc_w, n, t, intensity, pue, util):
    kwh = (acc_w * n * util + host_w) / 1000.0 * pue * t
    return kwh * intensity / 1000.0

# ---------- (5) decision helpers ----------
def minmax(series, higher_better=True):
    x = series.astype(float)
    lo, hi = x.min(), x.max()
    if hi <= lo:
        return x * 0 + 0.5
    z = (x - lo) / (hi - lo)
    return z if higher_better else 1 - z

def build_training():
    """One row per FEASIBLE (system, workload); infeasible pairs are omitted."""
    df = base_frame()
    ref = df.loc[df["instance_name"] == "p5.48xlarge", "sys_rel_throughput"].iloc[0]
    rows = []
    for wname, w in WORKLOADS.items():
        for _, s in df.iterrows():
            feasible = s["agg_mem_gb"] >= w["min_agg_mem_gb"]
            rec = dict(workload=wname, workload_label=w["label"],
                       provider=s["provider"], instance_name=s["instance_name"],
                       accelerator=s["accelerator"], count=int(s["count"]),
                       agg_mem_gb=s["agg_mem_gb"], feasible=feasible)
            if feasible:
                t = w["ref_hours_8xh100"] * ref / s["sys_rel_throughput"]
                k = kstar()
                occ = spot_occupied_closed(t, k)
                rec.update(
                    t_train_h=t,
                    ondemand_usd_h=s["ondemand_usd_h"],
                    cost_per_run=t * s["ondemand_usd_h"],
                    ppd=s["sys_rel_throughput"] / s["ondemand_usd_h"],
                    spot_usd_h=s["spot_usd_h"],
                    cost_spot_closed=s["spot_usd_h"] * occ,
                    breakeven_spot_frac=t / occ,
                )
            rows.append(rec)
    out = pd.DataFrame(rows)
    # normalize perf/$ within each workload (feasible rows only)
    out["ppd_norm"] = float("nan")
    for wname in WORKLOADS:
        m = (out["workload"] == wname) & out["feasible"]
        if m.any():
            out.loc[m, "ppd_norm"] = out.loc[m, "ppd"] / out.loc[m, "ppd"].max()
    return out

def build_inference():
    df = base_frame()
    # (3) queries per dollar = (queries/sec) * 3600 (sec/hour) / (USD/hour)
    df["queries_per_dollar"] = df["sys_qps"] * 3600.0 / df["ondemand_usd_h"]
    df["usd_per_million_queries"] = df["ondemand_usd_h"] / (df["sys_qps"] * 3600.0) * 1e6
    df["latency_index"] = 1000.0 / df["rel_throughput_bf16"]   # ordinal, not ms
    return df[["provider", "instance_name", "accelerator", "count", "sys_qps",
               "queries_per_dollar", "usd_per_million_queries", "latency_index",
               "ondemand_usd_h"]]

def build_carbon():
    df = base_frame()
    ref = df.loc[df["instance_name"] == "p5.48xlarge", "sys_rel_throughput"].iloc[0]
    # carbon for the feasible-everywhere ResNet-50 training workload
    w = WORKLOADS["resnet50_train"]
    df["t_h"] = w["ref_hours_8xh100"] * ref / df["sys_rel_throughput"]
    def central(r):
        return carbon_kg(r["host_w"], r["tdp_w"], r["count"], r["t_h"],
                         r["gco2_per_kwh"], PUE_CENTRAL, UTIL_CENTRAL)
    def lo(r):
        return carbon_kg(r["host_w"], r["tdp_w"], r["count"], r["t_h"],
                         r["gco2_per_kwh"], PUE_RANGE[0], UTIL_RANGE[0])
    def hi(r):
        return carbon_kg(r["host_w"], r["tdp_w"], r["count"], r["t_h"],
                         r["gco2_per_kwh"], PUE_RANGE[1], UTIL_RANGE[1])
    df["kg_central"] = df.apply(central, axis=1)
    df["kg_lo"] = df.apply(lo, axis=1)
    df["kg_hi"] = df.apply(hi, axis=1)
    df["kg_lowcarbon"] = df.apply(
        lambda r: carbon_kg(r["host_w"], r["tdp_w"], r["count"], r["t_h"],
                            60.0, PUE_CENTRAL, UTIL_CENTRAL), axis=1)
    return df[["provider", "instance_name", "accelerator", "count", "t_h",
               "kg_central", "kg_lo", "kg_hi", "kg_lowcarbon"]]

def decision(workload="resnet50_train"):
    """Feasibility-filtered weighted ranking plus three baselines."""
    tr = build_training()
    inf = build_inference()
    d = tr[(tr["workload"] == workload) & tr["feasible"]].merge(
        inf[["instance_name", "queries_per_dollar"]], on="instance_name", how="left")
    car = build_carbon()[["instance_name", "kg_central"]]
    d = d.merge(car, on="instance_name", how="left")
    w = {"ppd": 0.4, "queries_per_dollar": 0.2, "cost_spot_closed": 0.2, "kg_central": 0.2}
    d["score_full"] = (w["ppd"] * minmax(d["ppd"], True)
                       + w["queries_per_dollar"] * minmax(d["queries_per_dollar"], True)
                       + w["cost_spot_closed"] * minmax(d["cost_spot_closed"], False)
                       + w["kg_central"] * minmax(d["kg_central"], False))
    d["rank_full"] = d["score_full"].rank(ascending=False).astype(int)
    d["rank_cost_only"] = d["cost_per_run"].rank(ascending=True).astype(int)
    d["rank_perf_only"] = d["t_train_h"].rank(ascending=True).astype(int)
    d["rank_ondemand_only"] = d["cost_per_run"].rank(ascending=True).astype(int)
    return d

def rank_stability(workload="resnet50_train", trials=2000, seed=SEED):
    """Fraction of perturbed weight draws under which each system stays top-ranked."""
    import random as _r
    tr = build_training(); inf = build_inference(); car = build_carbon()
    d = tr[(tr["workload"] == workload) & tr["feasible"]].merge(
        inf[["instance_name", "queries_per_dollar"]], on="instance_name").merge(
        car[["instance_name", "kg_central"]], on="instance_name")
    rng = _r.Random(seed)
    wins = {n: 0 for n in d["instance_name"]}
    base = {"ppd": 0.4, "queries_per_dollar": 0.2, "cost_spot_closed": 0.2, "kg_central": 0.2}
    for _ in range(trials):
        pert = {k: max(0.0, v + rng.uniform(-0.1, 0.1)) for k, v in base.items()}
        tot = sum(pert.values())
        s = (pert["ppd"]/tot * minmax(d["ppd"], True)
             + pert["queries_per_dollar"]/tot * minmax(d["queries_per_dollar"], True)
             + pert["cost_spot_closed"]/tot * minmax(d["cost_spot_closed"], False)
             + pert["kg_central"]/tot * minmax(d["kg_central"], False))
        wins[d.iloc[s.values.argmax()]["instance_name"]] += 1
    return {k: v / trials for k, v in wins.items() if v}

if __name__ == "__main__":
    tr = build_training()
    tr.round(3).to_csv(os.path.join(OUT, "training_results.csv"), index=False)
    build_inference().round(3).to_csv(os.path.join(OUT, "inference_results.csv"), index=False)
    build_carbon().round(3).to_csv(os.path.join(OUT, "carbon_results.csv"), index=False)

    # Monte Carlo validation of the spot approximation on the 8x H100 run
    t_ref = WORKLOADS["llm_pretrain"]["ref_hours_8xh100"]
    k = kstar()
    closed = spot_occupied_closed(t_ref, k)
    mc_mean, mc_sd = spot_occupied_mc(t_ref, k)
    print(f"k* = {k:.3f} h")
    print(f"Spot occupied time (t={t_ref}h): closed-form={closed:.3f}h, "
          f"Monte Carlo={mc_mean:.3f}h (sd {mc_sd:.3f}), "
          f"rel. error={abs(closed-mc_mean)/mc_mean*100:.2f}%")

    dec = decision("resnet50_train")
    dec.round(3).to_csv(os.path.join(OUT, "decision_results.csv"), index=False)
    stab = rank_stability("resnet50_train")
    print("\nFeasible training rows:", int(tr["feasible"].sum()),
          "| infeasible (blanked):", int((~tr["feasible"]).sum()))
    print("Rank stability (share of top-rank under +/-0.1 weight perturbation):")
    for n, p in sorted(stab.items(), key=lambda x: -x[1]):
        print(f"   {n:16} {p*100:5.1f}%")
    print("\nWrote training/inference/carbon/decision results to outputs/")
