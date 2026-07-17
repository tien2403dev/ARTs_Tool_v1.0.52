from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from matplotlib.ticker import MultipleLocator, FuncFormatter
import numpy as np


class YieldFailDailyChart(FigureCanvas):

    def __init__(self):

        self.figure = Figure(
            figsize=(12, 5),
            constrained_layout=False
        )
        self.figure.subplots_adjust(top=0.82, bottom=0.15, left=0.06, right=0.94)
        super().__init__(self.figure)

        self.ax1 = self.figure.add_subplot(111)
        self.ax2 = self.ax1.twinx()

    def update_chart(
            self,
            dates,
            yields,
            scrap_series
    ):

        self.ax1.clear()
        self.ax2.clear()

        if not dates:
            self.draw_idle()
            return

        ax1 = self.ax1
        ax2 = self.ax2

        # ==================================
        # X NUMERIC
        # ==================================

        x = np.arange(len(dates))
        display_dates = [str(d) for d in dates]

        # ==================================
        # STACK BAR
        # ==================================

        bottom = np.zeros(len(dates))

        colors = [
            "#4E79A7", "#F28E2B", "#59A14F",
            "#E15759", "#B07AA1", "#76B7B2",
            "#EDC948", "#9C755F", "#FF9DA7",
            "#BAB0AC"
        ]

        for idx, (scrap_code, values) in enumerate(scrap_series.items()):

            bars = ax1.bar(
                x,
                values,
                width=0.55,
                bottom=bottom,
                label=scrap_code,
                color=colors[idx % len(colors)]
            )

            for bar, value in zip(bars, values):

                if value <= 0:
                    continue

                ax1.text(
                    bar.get_x() + bar.get_width() / 2,
                    bar.get_y() + value / 2,
                    str(value),
                    ha="center",
                    va="center",
                    fontsize=7,
                    color="white"
                )

            bottom += np.asarray(values)

        # ==================================
        # YIELD LINE
        # ==================================

        ax2.plot(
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

            ax2.annotate(
                f"{yi:.2f}%",
                (xi, yi),
                textcoords="offset points",
                xytext=(0, 8),
                ha="center",
                fontsize=7,
                color="red"
            )

        # ==================================
        # X AXIS
        # ==================================

        ax1.set_xticks(x)
        ax1.set_xticklabels(
            display_dates,
            fontsize=7
        )

        min_slots = 31

        ax1.set_xlim(
            -0.5,
            max(len(x) - 0.5, min_slots)
        )

        # ==================================
        # LEFT Y
        # ==================================

        max_fail = max(bottom) if len(bottom) else 0

        ax1.set_ylim(
            0,
            max_fail * 1.1 if max_fail > 0 else 1
        )

        ax1.set_ylabel("Fail Qty")

        # giữ nguyên logic cũ
        ax1.set_ylim(0, 200)

        ax1.yaxis.set_major_locator(
            MultipleLocator(20)
        )

        # ==================================
        # RIGHT Y
        # ==================================

        # valid_yields = [
        #     y for y in yields
        #     if y is not None
        # ]
        #
        # if valid_yields:
        #
        #     min_yield = min(valid_yields)
        #
        #     lower = max(
        #         99,
        #         min_yield - 0.5
        #     )
        #
        #     if lower >= 100:
        #         lower = 99.5
        #
        #     ax2.set_ylim(
        #         lower,
        #         100.5
        #     )
        ax2.set_ylim(90, 100)

        ax2.yaxis.set_major_locator(
            MultipleLocator(1)
        )

        ax2.yaxis.set_major_formatter(
            FuncFormatter(lambda x, pos: f"{int(x)}%")
        )

        ax2.set_ylabel("Prime Yield (%)")
        ax2.yaxis.set_label_position("right")
        ax2.yaxis.tick_right()
        ax2.yaxis.set_ticks_position("right")

        # ==================================
        # GRID
        # ==================================

        ax1.grid(
            which="major",
            axis="y",
            color="#D9D9D9",
            linewidth=0.8
        )

        ax1.grid(
            which="minor",
            axis="y",
            color="#F2F2F2",
            linewidth=0.5
        )

        ax1.set_axisbelow(True)

        # ==================================
        # REMOVE BORDER
        # ==================================

        for ax in (ax1, ax2):

            for spine in ax.spines.values():
                spine.set_visible(False)

        # ==================================
        # REMOVE TICKS
        # ==================================

        for ax in (ax1, ax2):

            ax.tick_params(
                axis="both",
                which="both",
                length=0
            )

        # ==================================
        # LEGEND
        # ==================================

        h1, l1 = ax1.get_legend_handles_labels()
        h2, l2 = ax2.get_legend_handles_labels()

        ax1.legend(
            h1 + h2,
            l1 + l2,
            loc="upper center",
            bbox_to_anchor=(0.5, 1.15),
            ncol=min(len(l1) + 1, 12),
            fontsize=8,
            frameon=False
        )

        # ==================================
        # LAYOUT
        # ==================================

        self.draw_idle()