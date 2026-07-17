import numpy as np

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from matplotlib.ticker import MultipleLocator, FuncFormatter
from datetime import datetime


class YieldMonthChart(FigureCanvasQTAgg):

    def __init__(self):

        self.fig = Figure(
            figsize=(12, 5),
            constrained_layout=True
        )

        super().__init__(self.fig)

        self.ax_ppm = self.fig.add_subplot(111)
        self.ax_yield = self.ax_ppm.twinx()

    def plot_data(
            self,
            data,
            selected_codes,
            all_scrap_codes
    ):

        self.ax_ppm.clear()
        self.ax_yield.clear()

        ax_ppm = self.ax_ppm
        ax_yield = self.ax_yield

        if not data:
            self.draw_idle()
            return

        # ==========================
        # PREPARE DATA
        # ==========================

        dates = [
            datetime.strptime(
                str(row[0]),
                "%Y%m%d"
            ).strftime("%d/%m")
            for row in data
        ]

        in_qty = [
            int(row[1] or 0)
            for row in data
        ]

        cum_yield = [
            float(str(row[4]).replace("%", ""))
            for row in data
        ]

        x = np.arange(len(dates))

        # ==========================
        # IN AREA
        # ==========================

        ax_ppm.fill_between(
            x,
            in_qty,
            alpha=0.15,
            label="In"
        )

        ax_ppm.grid(
            which="minor",
            axis="y",
            color="#F2F2F2",
            linewidth=0.5
        )

        ax_ppm.set_yticks([])

        ax_ppm.spines["right"].set_visible(False)

        # ==========================
        # STACK BAR
        # ==========================

        code_to_col = {
            code: idx + 5
            for idx, code in enumerate(all_scrap_codes)
        }

        bottom = np.zeros(
            len(data),
            dtype=float
        )

        for code in selected_codes:

            col_index = code_to_col.get(code)

            if col_index is None:
                continue

            values = np.asarray(
                [
                    float(row[col_index] or 0)
                    for row in data
                ],
                dtype=float
            )

            ax_ppm.bar(
                x,
                values,
                bottom=bottom,
                width=0.6,
                label=code
            )

            bottom += values

        # ==========================
        # YIELD
        # ==========================

        ax_yield.plot(
            x,
            cum_yield,
            marker="o",
            linewidth=2,
            label="Cum Yield (%)"
        )

        for xi, y in zip(x, cum_yield):

            ax_yield.text(
                xi,
                y + 0.03,
                f"{y:.2f}%",
                ha="center",
                fontsize=8
            )

        # ==========================
        # AXIS
        # ==========================

        ax_ppm.set_ylabel("PPM")
        ax_ppm.set_xlabel("Day")

        ax_yield.set_ylabel("Cum Yield (%)")
        ax_yield.yaxis.set_label_position("right")
        ax_yield.yaxis.tick_right()
        ax_yield.yaxis.set_ticks_position("right")

        ymin = min(cum_yield)
        ymax = max(cum_yield)

        margin = (ymax - ymin) * 0.2

        if margin == 0:
            margin = 0.5

        ax_yield.set_ylim(
            ymin - margin,
            ymax + margin
        )

        ax_yield.yaxis.set_major_formatter(
            FuncFormatter(
                lambda x, pos: f"{x:.0f}%"
            )
        )

        ax_yield.set_ylim(90, 100.5)

        ax_yield.yaxis.set_major_locator(
            MultipleLocator(2)
        )

        ax_ppm.set_ylim(0, 20000)

        ax_ppm.yaxis.set_major_locator(
            MultipleLocator(2000)
        )

        # ==========================
        # LEGEND
        # ==========================

        h1, l1 = ax_ppm.get_legend_handles_labels()

        h2, l2 = ax_yield.get_legend_handles_labels()

        ax_ppm.legend(
            h1 + h2,
            l1 + l2,
            loc="upper center",
            bbox_to_anchor=(0.5, 1.15),
            ncol=8,
            frameon=False
        )

        # ==========================
        # STYLE
        # ==========================

        ax_ppm.set_title("")

        for ax in (ax_ppm, ax_yield):

            for spine in ax.spines.values():
                spine.set_visible(False)

            ax.tick_params(
                axis="both",
                which="both",
                length=0
            )

        ax_ppm.set_axisbelow(True)

        ax_ppm.grid(
            axis="y",
            which="major",
            linestyle="--",
            linewidth=0.8,
            color="#D9D9D9"
        )

        ax_yield.grid(False)

        ax_ppm.set_xticks(x)

        ax_ppm.set_xticklabels(
            dates,
            rotation=0
        )

        min_slots = 31

        ax_ppm.set_xlim(
            -0.5,
            max(len(x) - 0.5, min_slots)
        )

        self.draw_idle()

    def clear_chart(self):
        self.ax_ppm.clear()
        self.ax_yield.clear()
        self.draw_idle()

