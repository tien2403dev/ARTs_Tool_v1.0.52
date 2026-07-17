from matplotlib.backends.backend_qtagg import (
    FigureCanvasQTAgg as FigureCanvas
)

from matplotlib.figure import Figure
from matplotlib.ticker import MultipleLocator, FuncFormatter
import numpy as np


class ModelDailyChart(FigureCanvas):

    def __init__(self):

        self.figure = Figure(
            figsize=(12, 6)
        )

        super().__init__(self.figure)

        self.ax1 = self.figure.add_subplot(111)
        self.ax2 = self.ax1.twinx()

        self.figure.tight_layout(rect=[0, 0, 1, 0.88])

    def clear_chart(self):

        self.ax1.clear()
        self.ax2.clear()
        self.draw_idle()

    def update_chart(
            self,
            dates,
            yields,
            scrap_series
    ):

        self.ax1.clear()
        self.ax2.clear()

        # =======================
        # X axis
        # =======================

        x = np.arange(len(dates))
        bottom = np.zeros(len(dates))

        colors = [
            "#4E79A7", "#F28E2B", "#59A14F",
            "#E15759", "#B07AA1", "#76B7B2",
            "#EDC948", "#9C755F", "#FF9DA7",
            "#BAB0AC"
        ]

        # =======================
        # STACK BAR
        # =======================

        for idx, (scrap_code, values) in enumerate(scrap_series.items()):

            bars = self.ax1.bar(
                x,
                values,
                width=0.5,
                bottom=bottom,
                label=scrap_code,
                color=colors[idx % len(colors)]
            )

            for bar, value in zip(bars, values):

                if value <= 0:
                    continue

                self.ax1.text(
                    bar.get_x() + bar.get_width() / 2,
                    bar.get_y() + value / 2,
                    str(value),
                    ha="center",
                    va="center",
                    fontsize=7,
                    color="white"
                )

            bottom += np.array(values)

        # =======================
        # YIELD LINE
        # =======================

        self.ax2.plot(
            x,
            yields,
            color="gray",
            linewidth=1.5,
            marker="o",
            markersize=3,
            label="Prime Yield"
        )

        for xi, yi in zip(x, yields):

            if yi is None:
                continue

            self.ax2.annotate(
                f"{yi:.2f}%",
                (xi, yi),
                textcoords="offset points",
                xytext=(0, 8),
                ha="center",
                fontsize=7,
                color="red"
            )

        # =======================
        # X AXIS
        # =======================

        self.ax1.set_xticks(x)
        self.ax1.set_xticklabels(
            dates,
            fontsize=7
        )

        min_slots = 31

        self.ax1.set_xlim(
            -0.5,
            max(len(x) - 0.5, min_slots)
        )

        # =======================
        # LEFT Y
        # =======================

        self.ax1.set_ylim(
            0,
            200
        )

        self.ax1.yaxis.set_major_locator(
            MultipleLocator(20)
        )

        self.ax1.set_ylabel(
            "Fail Qty"
        )

        # =======================
        # RIGHT Y
        # =======================

        self.ax2.set_ylim(
            90,
            100
        )

        self.ax2.yaxis.set_major_locator(
            MultipleLocator(1)
        )

        self.ax2.yaxis.set_major_formatter(
            FuncFormatter(
                lambda x, pos: f"{x:.1f}%"
            )
        )

        self.ax2.set_ylabel(
            "Prime Yield (%)"
        )
        self.ax2.yaxis.set_label_position("right")
        self.ax2.yaxis.tick_right()
        self.ax2.yaxis.set_ticks_position("right")

        # =======================
        # GRID
        # =======================

        self.ax1.grid(
            which="major",
            axis="y",
            color="#D9D9D9",
            linewidth=0.8
        )

        self.ax1.grid(
            which="minor",
            axis="y",
            color="#F2F2F2",
            linewidth=0.5
        )

        self.ax1.set_axisbelow(True)

        # =======================
        # BORDER
        # =======================

        for ax in (self.ax1, self.ax2):

            for spine in ax.spines.values():
                spine.set_visible(False)

        # =======================
        # TICKS
        # =======================

        self.ax1.tick_params(
            axis="both",
            which="both",
            length=0
        )

        self.ax2.tick_params(
            axis="both",
            which="both",
            length=0
        )

        # =======================
        # LEGEND
        # =======================

        h1, l1 = self.ax1.get_legend_handles_labels()
        h2, l2 = self.ax2.get_legend_handles_labels()

        self.ax1.legend(
            h1 + h2,
            l1 + l2,
            loc="upper center",
            bbox_to_anchor=(0.5, 1.18),
            ncol=min(len(l1) + 1, 12),
            fontsize=8,
            frameon=False
        )

        self.figure.tight_layout(
            rect=[0, 0, 1, 0.88]
        )

        self.draw_idle()