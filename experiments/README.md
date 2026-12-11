# Living Performance-Per-Dollar Atlas for Cloud GPUs

A reproducible pipeline that joins **public, non-licensed** machine-learning
benchmark performance to **public cloud list/spot prices** to compute
per-workload, **feasibility-aware** performance-per-dollar, interruption-aware
spot cost, inference economics, and carbon-adjusted cost for cloud GPUs. It
accompanies the manuscript *"A Living, Reproducible Performance-Per-Dollar Atlas
for Cloud Graphics Processing Units."*

Every table and figure in the paper is produced by running this code over the
files in `data/`. Refresh those files from the live sources below and re-run to
regenerate an up-to-date atlas.

## Honesty / provenance

- **Performance values are analytical ESTIMATES**, scaled from a reference
  MLPerf-derived throughput (datacenter closed division, Training v4.0/v4.1).
  They are modeled projections, not runs executed by the authors.
- **Prices are a dated public LIST/SPOT snapshot** (2025-02-01), retained as a
  historical baseline. Refresh from the interfaces below.
- Infeasible workload/system pairs (e.g. large-model pre-training on one GPU)
  are **left blank**, never imputed.

## Quick start

```bash
pip install -r requirements.txt
python src/atlas.py        # training/inference/carbon/decision results + Monte Carlo + stability
python src/equations.py    # eq1..eq5 .png (math images)
python src/figures.py      # fig1..fig6 .png
```

## Regenerate the paper's tables and figures

| Paper object | Produced by | Output file(s) |
|---|---|---|
| Table 1 (ResNet-50 training) | `python src/atlas.py` | `outputs/training_results.csv` (workload=resnet50_train) |
| Table 2 (LLM pre-training, feasibility-gated) | `python src/atlas.py` | `outputs/training_results.csv` (workload=llm_pretrain; infeasible rows flagged) |
| Table 3 (inference) | `python src/atlas.py` | `outputs/inference_results.csv` |
| Table 4 (carbon + sensitivity) | `python src/atlas.py` | `outputs/carbon_results.csv` |
| Monte Carlo spot validation + break-even | `python src/atlas.py` | console + `fig3_mc_validation.png` |
| Decision + baselines + rank stability | `python src/atlas.py` | `outputs/decision_results.csv` + console |
| Figure 1 (architecture) | `python src/figures.py` | `outputs/fig6_architecture.png` |
| Figures 2-6 | `python src/figures.py` | `outputs/fig1..fig5_*.png` |
| Equations 1-5 | `python src/equations.py` | `outputs/eq1..eq5.png` |

## Model equations (in the paper)

1. **Training cost / perf-per-dollar** — `C_train = t·c`, `PPD = R/c`.
2. **Effective spot cost (first-order approx.)** —
   `C_eff = c_spot·[ t + (t/k)·δ + λ·t·(k/2 + r) ]`, optimum `k* = sqrt(2δ/λ)`;
   validated by a seeded Monte Carlo simulation on the elapsed timeline.
3. **Inference queries-per-dollar** — `QPD = Q·3600 / c` (Q in queries/second).
4. **Carbon per run** — `E_CO2 = [(P_acc·n + P_host)·t·φ / 1000]·I(region)`, with
   host overhead scaling by accelerator count and a PUE/utilization sweep.
5. **Weighted decision score** — `S = Σ w_i·m̂_i`, applied only to feasible
   systems, with cost-only / performance-only / on-demand-only baselines and
   rank-stability under weight perturbation.

Tunable parameters are at the top of `src/atlas.py`
(`PUE_*`, `HOST_*`, `UTIL_*`, `DELTA_CKPT_H`, `R_RESTART_H`, `LAMBDA_PER_H`,
`SEED`, `MC_TRIALS`, `WORKLOADS`).

## Data files (`data/`)

| file | contents |
|---|---|
| `accelerators.csv` | per-accelerator benchmark-derived throughput ratios, inference QPS, memory, TDP, source |
| `instances.csv` | provider instance -> canonical (accelerator, count, interconnect, scaling) |
| `pricing.csv` | on-demand and spot prices per instance/region, snapshot date + source |
| `carbon.csv` | regional grid carbon intensity (gCO2/kWh), with source |

## Refreshing from live public sources

- **AWS** — on-demand via the public Price List; spot history via EC2
  `DescribeSpotPriceHistory` (publishes spot *price* history, **not** a direct
  preemption probability; the interruption rate λ is a documented, swept input).
- **Google Cloud** — on-demand and spot via the Cloud Billing Catalog interface.
- **Microsoft Azure** — on-demand and spot via the Retail Prices interface.
- **MLPerf performance** — validated results published openly by MLCommons
  (Training and Inference rounds; cite exact round and submission identifiers).
- **Carbon** — regional grid-intensity data (methodology after Dodge et al., 2022).

## Repository layout

```
gpu-atlas/
├── data/         public input CSVs (editable; refresh and re-run)
├── src/          atlas.py, equations.py, figures.py
├── outputs/      generated results CSVs and figures
├── requirements.txt
└── README.md
```

## License

Code: MIT. Input data are public, non-licensed values compiled from the sources
cited in each CSV's `source` column.
