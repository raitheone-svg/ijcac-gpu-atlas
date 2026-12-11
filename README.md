# IJCAC GPU Atlas — Experiments and Manuscript

Reproducible research package for *A Living, Reproducible Performance-Per-Dollar
Atlas for Cloud Graphics Processing Units* (submitted to IJCAC).

Open this folder in VS Code (`File > Open Folder…`).

## Layout

```
ijcac-gpu-atlas/
├── experiments/      the runnable pipeline (data, code, extraction, outputs)
│   ├── data/         public input CSVs (editable; refresh and re-run)
│   ├── src/          atlas.py (Eqs 1–5), equations.py, figures.py
│   ├── extraction/   mlperf_fetch.py — REAL MLPerf data extraction
│   ├── outputs/      generated results CSVs + figures (+ mlperf_anchors.csv)
│   ├── requirements.txt
│   └── README.md     full pipeline documentation
└── manuscript/       build scripts + the compiled PDFs
    ├── build_manuscript.py     rebuilds the paper (reads experiments/outputs)
    ├── build_response.py       rebuilds the response-to-reviewer letter
    ├── Performance-Per-Dollar-Atlas-Cloud-GPUs-IJCAC.pdf
    └── Response-to-Reviewer-IJCAC.pdf
```

## Quick start

```bash
cd experiments
python3 -m pip install -r requirements.txt
python3 src/atlas.py          # training/inference/carbon/decision + Monte Carlo + stability
python3 src/equations.py      # eq1..eq5 images
python3 src/figures.py        # fig1..fig6 images
python3 extraction/mlperf_fetch.py   # pull REAL MLPerf time-to-train anchors

# rebuild the paper from the generated outputs
cd ../manuscript
python3 build_manuscript.py
```

## What is REAL vs MODELED (honesty)

- **MLPerf-anchored (real):** H100 and A100 training throughput. The A100-to-H100
  ratio of 0.33 comes from real MLPerf Training time-to-train (BERT): a 64×A100
  run (2.642 min, v4.0 JuniperNetworks) vs a 64×H100 run (0.878 min, v4.1 NVIDIA).
  8×H100 = 5.476 min, 8×H200 = 5.326 min, 8×B200 = 3.711 min. See
  `experiments/outputs/mlperf_anchors.csv` and re-pull with `mlperf_fetch.py`.
- **Modeled estimates (labeled):** T4, L4, A10G training rates (not submitted to
  MLPerf Training); all inference throughput; the Feb-2025 price snapshot
  (historical baseline). These are clearly flagged in the data files and paper.

## Data sources (all public, non-licensed)

- MLPerf Training results: `github.com/mlcommons/training_results_v4.1` and `…v4.0`.
- Cloud prices: AWS/GCP/Azure public pricing + spot-history interfaces (snapshot).
- Grid carbon intensity: public regional factors (method after Dodge et al., 2022).

## Git

This is a plain folder. To make it a git repo: `git init && git add -A && git commit -m "initial"`.

## License

Code is released under the MIT License (see `LICENSE`). The input data are
public, non-licensed values compiled from the sources cited in each data file;
the MLPerf performance anchors are derived from the public MLCommons result
repositories.
