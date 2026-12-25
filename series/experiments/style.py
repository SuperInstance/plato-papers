"""One look for all figures: three colours, thin lines, no more ink than needed."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, AQUA, INK, SOFT, GRID = "#257de0", "#f47230", "#00b894", "#191919", "#666666", "#e4e4e4"
FIGURES = Path(__file__).parent.parent / "figures"
plt.rcParams.update({
    "font.size": 10, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT,
    "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True, "lines.linewidth": 2,
    "axes.titlesize": 11, "axes.titlelocation": "left", "legend.frameon": False, "savefig.facecolor": "white",
})


def save(fig, name):
    FIGURES.mkdir(exist_ok=True)
    fig.savefig(FIGURES / name, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("figure", name)
