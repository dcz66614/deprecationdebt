#!/usr/bin/env python3
"""Figures from results/summary.json only."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT = Path(__file__).resolve().parent.parent
s = json.loads((ROOT / "results/summary.json").read_text())

# Fig1: composition + sensitivities residual pct
labels = ["Headline", "+ abandoned\n(same-vendor excl.)",
          "+ same-vendor\n(abandoned excl.)", "+ both"]
blocks = [s["headline"], s["sensitivities"]["include_abandoned_downstream"],
          s["sensitivities"]["include_same_vendor"],
          s["sensitivities"]["include_both"]]
fig, ax = plt.subplots(figsize=(7, 3.6))
vals = [b["residual_pct"] for b in blocks]
bars = ax.bar(labels, vals, color=["#b03a2e", "#7f8c8d", "#7f8c8d", "#7f8c8d"])
for bar, b in zip(bars, blocks):
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.4,
            f"{b['residual_pct']:.2f}%\n({b['old_only_k']:,}/{b['denominator']:,})",
            ha="center", va="bottom", fontsize=8)
ax.set_ylabel("Residual old-edge share (%)")
ax.set_title("Residual share, unique-edge: headline and orthogonal sensitivities")
ax.set_ylim(0, max(vals) * 1.25 + 2)
fig.tight_layout()
fig.savefig(ROOT / "figures/fig1_sensitivities.png", dpi=200)
plt.close(fig)

# Fig2: residual by pair union-size bin
bins = ["1", "2-5", "6-20", "21-100", ">100", "mixed"]
fig, ax = plt.subplots(figsize=(7, 3.6))
vals = [s["union_size_bins_unique_edge"][b]["residual_pct"] or 0 for b in bins]
bars = ax.bar(bins, vals,
              color=["#2e6da4"] * 5 + ["#b0b0b0"])
for bar, b in zip(bars, bins):
    blk = s["union_size_bins_unique_edge"][b]
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.4,
            f"{blk['residual_pct']:.1f}%\n({blk['old_only_k']:,}/{blk['denominator']:,})",
            ha="center", va="bottom", fontsize=8)
ax.set_xlabel("Generating-pair union-edge bin (unique-edge; mixed = bins disagree)")
ax.set_ylabel("Residual old-edge share (%)")
ax.set_title("Residual share by pair size, unique-edge counting")
ax.set_ylim(0, max(vals) * 1.25 + 2)
fig.tight_layout()
fig.savefig(ROOT / "figures/fig2_bins.png", dpi=200)
plt.close(fig)
print("figures written")
