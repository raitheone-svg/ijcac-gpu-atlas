#!/usr/bin/env python3
"""
Real public-MLPerf-data extraction for the cloud-GPU atlas.

Fetches MLPerf Training result logs from the public MLCommons GitHub results
repositories (raw.githubusercontent.com), parses the official time-to-train from
each run's run_start/run_stop MLLOG events, and reports the median across the
compliant runs for each (system, benchmark). It also reads each system's public
systems/<name>.json for accelerator model and GPU count.

No API key and no licensed data are required; everything is public. Output is
written to outputs/mlperf_anchors.csv with full provenance (repo, system,
benchmark, result files, GPU model, GPU count).
"""
import csv, json, os, statistics, sys, urllib.request

RAW = "https://raw.githubusercontent.com/mlcommons"
TIMEOUT = 25
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "outputs")
os.makedirs(OUT, exist_ok=True)

# (repo, submitter, system, benchmark, n_result_files)  -- paths verified public
TARGETS = [
    ("training_results_v4.1", "NVIDIA", "eos_ngc23.04_pytorch", "bert", 10),
    ("training_results_v4.1", "NVIDIA", "h200_ngc23.09_pytorch", "bert", 10),
    ("training_results_v4.1", "NVIDIA", "b200_preview_pytorch", "bert", 10),
]

def get(url):
    with urllib.request.urlopen(url, timeout=TIMEOUT) as r:
        return r.read().decode("utf-8", "replace")

def ttt_minutes(text):
    start = stop = None
    for line in text.splitlines():
        if ":::MLLOG" not in line:
            continue
        try:
            d = json.loads(line.split(":::MLLOG", 1)[1].strip())
        except Exception:
            continue
        if d.get("key") == "run_start":
            start = d["time_ms"]
        elif d.get("key") == "run_stop" and d.get("metadata", {}).get("status") == "success":
            stop = d["time_ms"]
    if start and stop and stop > start:
        return (stop - start) / 1000.0 / 60.0
    return None

def system_spec(repo, submitter, system):
    d = json.loads(get(f"{RAW}/{repo}/main/{submitter}/systems/{system}.json"))
    return d.get("accelerator_model_name"), d.get("number_of_nodes"), d.get("accelerators_per_node")

def main():
    rows = []
    for repo, sub, sysname, bench, n in TARGETS:
        model, nodes, pernode = system_spec(repo, sub, sysname)
        gpus = int(nodes) * int(pernode)
        times = []
        for i in range(n):
            url = f"{RAW}/{repo}/main/{sub}/results/{sysname}/{bench}/result_{i}.txt"
            try:
                t = ttt_minutes(get(url))
            except Exception:
                t = None
            if t:
                times.append(t)
        if times:
            med = statistics.median(times)
            rows.append(dict(repo=repo, submitter=sub, system=sysname, benchmark=bench,
                             gpu_model=model, gpus=gpus, n_runs=len(times),
                             median_ttt_min=round(med, 3),
                             per_gpu_rate=round(1.0 / (med * gpus), 6)))
            print(f"{model:32} {gpus:3d} GPU  {bench:5}  median TTT={med:7.3f} min "
                  f"(n={len(times)})  [{repo}/{sub}/{sysname}]")
    with open(os.path.join(OUT, "mlperf_anchors.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    print("\nWrote outputs/mlperf_anchors.csv")
    return rows

if __name__ == "__main__":
    main()
