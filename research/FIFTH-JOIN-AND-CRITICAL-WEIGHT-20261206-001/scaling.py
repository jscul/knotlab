"""Plot the three registered size windows and the independently held-out fourth."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, MultipleLocator

HERE = Path(__file__).resolve().parent
STUDY = HERE.name + "A"
GRID = HERE.parents[1] / "artifacts" / STUDY / (STUDY + "-E001_fine_weights") / "finite_grid.csv"
COLORS = ["#a7853a", "#569ead", "#2b606f", "#88395b"]
SERIES = [
    ("discovery", 250_000, "62,500 → 250,000"),
    ("discovery", 1_000_000, "250,000 → 1 million"),
    ("discovery", 4_000_000, "1 → 4 million"),
    ("validation", 16_000_000, "4 → 16 million, held out"),
]


def plot():
    with GRID.open() as stream:
        rows = [r for r in csv.DictReader(stream) if 3.74 <= float(r["weight"]) <= 3.76]
    fig, (height, selvage) = plt.subplots(2, 1, figsize=(9.6, 6.2), sharex=True, layout="constrained",
                                         gridspec_kw={"height_ratios": [1.5, 1]})
    for (cohort, age, label), color in zip(SERIES, COLORS, strict=True):
        sample = sorted((r for r in rows if r["cohort"] == cohort and int(r["names"]) == age),
                        key=lambda r: float(r["weight"]))
        assert len(sample) == 21
        weights = [float(r["weight"]) for r in sample]
        alpha = [float(r["alpha_factor4"]) for r in sample]
        held = cohort == "validation"
        height.plot(weights, alpha, color=color, linewidth=2 if held else 1.35,
                    marker="o" if held else ".", markersize=4, label=label)
        if held:
            height.fill_between(weights, [float(r["alpha_ci_low"]) for r in sample],
                                [float(r["alpha_ci_high"]) for r in sample], color=color, alpha=0.13)
            for column, name, shade, style in [
                ("current_selvage", "Current selvage", "#2b606f", "-"),
                ("historical_peak_selvage", "Largest selvage reached", "#88395b", "--"),
            ]:
                selvage.plot(weights, [float(r[column]) for r in sample], color=shade,
                             linestyle=style, marker=".", label=name, linewidth=1.9)
    height.set_title("How fast the seed radius grows", loc="left", fontweight="bold")
    height.set_ylabel("Fitted radius exponent")
    height.axhline(0.25, color="#858789", lw=0.7, ls=":", zorder=0)
    height.axhline(0.5, color="#858789", lw=0.7, ls=":", zorder=0)
    height.legend(loc="best", ncol=2, fontsize=9)
    selvage.set_title("Selvage at 16 million names", loc="left", fontweight="bold")
    selvage.set_ylabel("Median over 16 tapes")
    selvage.set_yscale("log")
    selvage.legend(loc="best", ncol=2, fontsize=9)
    selvage.set_xlabel("Weight of an old closing")
    selvage.xaxis.set_major_locator(MultipleLocator(0.005))
    selvage.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.3f}"))
    for ax in (height, selvage):
        ax.grid(axis="y", alpha=0.18)
        ax.spines[["right", "top"]].set_visible(False)
        ax.set_xlim(3.7397, 3.7603)
    fig.savefig(HERE / "scaling.png", dpi=145, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    plot()
