#!/usr/bin/env python3
"""Render the five model equations as clean PNGs using matplotlib mathtext."""
import os, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "outputs")
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"mathtext.fontset": "cm", "font.family": "serif"})

EQS = {
    "eq1": r"$C_{\mathrm{train}}(w,s) = t(w,s)\cdot c(s)"
           r"\qquad \mathrm{PPD}(w,s) = R(w,s)\,/\,c(s)\qquad\qquad(1)$",
    "eq2": r"$C_{\mathrm{eff}} = c_{\mathrm{spot}}\left[\,t + \frac{t}{k}\,\delta"
           r" + \lambda\,t\left(\frac{k}{2} + r\right)\right],\qquad"
           r"k^{*} = \sqrt{2\delta/\lambda}\qquad\qquad(2)$",
    "eq3": r"$\mathrm{QPD}(w,s \,|\, L \leq L_{\max}) = Q(w,s)\,/\,c(s)"
           r"\qquad\qquad(3)$",
    "eq4": r"$E_{\mathrm{CO_2}}(w,s,g) = \left[\frac{(P_{\mathrm{acc}}\,n"
           r" + P_{\mathrm{host}})\,t\,\varphi}{1000}\right]\cdot I(g)"
           r"\qquad\qquad(4)$",
    "eq5": r"$S(s) = \sum_{i} w_{i}\,\hat{m}_{i}(s)\qquad\mathrm{with}\qquad"
           r"\sum_{i} w_{i} = 1\qquad\qquad(5)$",
}

for name, tex in EQS.items():
    fig = plt.figure(figsize=(6.2, 0.6))
    fig.text(0.5, 0.5, tex, ha="center", va="center", fontsize=15)
    fig.savefig(os.path.join(OUT, f"{name}.png"), dpi=200,
                bbox_inches="tight", pad_inches=0.05, transparent=True)
    plt.close(fig)
print("Wrote 5 equation images to outputs/")
