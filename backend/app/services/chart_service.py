from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from app.models.schemas import ChartSpec


def render_chart(chart: ChartSpec, output_path: Path) -> Path:
    fig, ax = plt.subplots(figsize=(8, 4.5))
    fig.patch.set_facecolor("#0f172a")
    ax.set_facecolor("#0f172a")

    colors = ["#6366f1", "#8b5cf6", "#a78bfa", "#c4b5fd", "#ddd6fe"]
    ctype = chart.chart_type.lower()

    if ctype == "pie":
        ax.pie(chart.values, labels=chart.labels, colors=colors[: len(chart.values)], autopct="%1.0f%%")
    elif ctype == "line":
        ax.plot(chart.labels, chart.values, color="#6366f1", marker="o", linewidth=2)
        ax.tick_params(colors="white")
    else:
        ax.bar(chart.labels, chart.values, color=colors[: len(chart.values)])
        ax.tick_params(colors="white")

    ax.set_title(chart.title, color="white", fontsize=14, pad=12)
    for spine in ax.spines.values():
        spine.set_color("#334155")

    fig.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    return output_path
