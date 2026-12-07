"""Plot the registered finite-size windows from the matched-tape summaries."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

study = Path(__file__).resolve().parent
raw = study.parents[1] / "artifacts" / (study.name + "A")
summary_path, = raw.glob("*/physical_summary.json")
summary = json.loads(summary_path.read_text())["per_weight_and_size"]
weights = range(360, 392, 2)
x = [w / 100 for w in weights]
fig, (growth, selvage) = plt.subplots(2, 1, sharex=True, figsize=(8.8, 6.5),
                                      gridspec_kw={"height_ratios": [1.25, 1]})
colors = ["#27627c", "#a6481d"]
for index, (end, label) in enumerate([("250000", "62,500 to 250,000"),
                                       ("1000000", "250,000 to 1,000,000")]):
    values = [summary[str(w)][end] for w in weights]
    slopes = [row["size_slopes"]["2"]["eccentricity"] for row in values]
    medians = [row["summary"]["median"] for row in slopes]
    lower = [mid - row["simultaneous"]["ci"][0] for mid, row in zip(medians, slopes)]
    upper = [row["simultaneous"]["ci"][1] - mid for mid, row in zip(medians, slopes)]
    offset = (index - 0.5) * .002
    xpos = [v + offset for v in x]
    growth.errorbar(xpos, medians, yerr=[lower, upper], marker=["o","s"][index],
                    capsize=2.2, linewidth=1.5, elinewidth=.9, markersize=4,
                    color=colors[index], label=label)
    fractions = [row["metrics"]["selvage_fraction"]["median"] for row in values]
    selvage.semilogy(x, fractions, marker=["o","s"][index], color=colors[index],
                     linewidth=1.6, markersize=4, label=f'{int(end):,} names')
for ax in (growth, selvage):
    ax.axvspan(3.74, 3.76, color="#cdbf96", alpha=.23, zorder=0, linewidth=0)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(visible=True, axis="y", color="#c7ccce", linewidth=.55)
    ax.tick_params(axis="both", labelsize=9)
growth.set_ylabel("Fitted step-radius exponent")
growth.set_yticks([0, .25, .5, .75, 1, 1.25])
growth.set_title("Step radius from the three seed names as the weave grows", loc="left",
                 fontsize=12, fontweight="bold")
growth.legend(loc="upper left", ncols=1, frameon=False, fontsize=9,
              title="Fit window in names", title_fontsize=9)
selvage.set_yticks([1e-4,1e-3,1e-2,1e-1])
selvage.yaxis.set_major_formatter(PercentFormatter(1, decimals=2))
selvage.set_ylabel("Names on the selvage")
selvage.set_xlabel("Weight of an old close (λ)")
selvage.set_xticks([3.60,3.64,3.68,3.72,3.74,3.76,3.80,3.84,3.88,3.90])
selvage.set_title("How much of the growing weave is still on its selvage",
                  loc="left", fontsize=12, fontweight="bold")
selvage.legend(loc="upper right", frameon=False, fontsize=9)
fig.subplots_adjust(left=.13, right=.98, top=.94, bottom=.11, hspace=.32)
fig.savefig(study / "scaling.png", dpi=155, facecolor="white")
