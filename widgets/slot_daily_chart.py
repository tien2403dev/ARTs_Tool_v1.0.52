from matplotlib.backends.backend_qtagg import (
    FigureCanvasQTAgg as FigureCanvas
)
from matplotlib.figure import Figure
from matplotlib.ticker import MultipleLocator
from matplotlib.ticker import FuncFormatter
import numpy as np

###BIEU DO 1 SLOT CU THE CÁC NGAY TRONG THANG
class SlotDailyChart(FigureCanvas):

    def __init__(self):

        self.figure = Figure(
            figsize=(12, 5),
            constrained_layout=True
        )

        super().__init__(self.figure)

        self.ax1 = self.figure.add_subplot(111)
        self.ax2 = self.ax1.twinx()

        # self.figure.tight_layout()

    def clear_chart(self):

        self.ax1.clear()
        self.ax2.clear()
        self.draw_idle()

    def update_chart(
            self,
            dates,
            yields,
            scrap_series,
            eqp,
            handler,
            zone,
            slot
    ):

        self.ax1.clear()
        self.ax2.clear()

        # ====================================
        # FORMAT DATE
        # ====================================

        display_dates = [
            f"{str(d)[6:8]}/{str(d)[4:6]}"
            if len(str(d)) == 8 else str(d)
            for d in dates
        ]

        x = np.arange(len(dates))
        bottom = np.zeros(len(dates))

        colors = [
            "#4E79A7", "#F28E2B", "#E15759",
            "#76B7B2", "#59A14F", "#EDC948",
            "#B07AA1", "#FF9DA7", "#9C755F",
            "#BAB0AC"
        ]

        # ====================================
        # STACK BAR
        # ====================================

        for idx, (scrap_code, values) in enumerate(scrap_series.items()):

            bars = self.ax2.bar(
                x,
                values,
                width=0.55,
                bottom=bottom,
                label=scrap_code,
                color=colors[idx % len(colors)]
            )

            for bar, value in zip(bars, values):

                if value > 0:

                    self.ax2.text(
                        bar.get_x() + bar.get_width() / 2,
                        bar.get_y() + value,
                        str(value),
                        ha="center",
                        va="bottom",
                        fontsize=7
                    )

            bottom += np.array(values)

        # ====================================
        # YIELD LINE
        # ====================================

        self.ax1.plot(
            x,
            yields,
            color="black",
            marker="o",
            linewidth=1.5,
            label="Prime Yield"
        )

        for xi, yi in zip(x, yields):

            if yi is None:
                continue

            self.ax1.annotate(
                f"{yi:.2f}%",
                (xi, yi),
                xytext=(0, 5),
                textcoords="offset points",
                ha="center",
                fontsize=7,
                color="red"
            )

        # ====================================
        # X AXIS
        # ====================================

        self.ax1.set_xticks(x)
        self.ax1.set_xticklabels(
            display_dates,
            fontsize=8
        )

        self.ax1.set_xlabel("Date")

        min_slots = 31

        self.ax1.set_xlim(
            -0.5,
            max(len(x) - 0.5, min_slots)
        )

        # ====================================
        # LEFT Y
        # ====================================

        self.ax1.set_ylabel(
            "Prime Yield (%)"
        )

        self.ax1.set_ylim(
            90,
            100
        )
        self.ax1.yaxis.set_major_locator(
            MultipleLocator(1)
        )

        # self.ax1.yaxis.set_major_formatter(
        #     FuncFormatter(
        #         lambda x, pos: f"{x:.1f}%"
        #     )
        # )

        # ====================================
        # RIGHT Y
        # ====================================

        max_fail = max(bottom) if len(bottom) else 0

        self.ax2.set_ylim(
            0,
            max(100, max_fail)
        )

        self.ax2.set_ylabel(
            "Fail Qty"
        )
        self.ax2.yaxis.set_label_position("right")
        self.ax2.yaxis.tick_right()
        self.ax2.yaxis.set_ticks_position("right")

        self.ax2.yaxis.set_major_locator(
            MultipleLocator(20)
        )

        # ====================================
        # GRID
        # ====================================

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

        # ====================================
        # REMOVE BORDER
        # ====================================

        for ax in (self.ax1, self.ax2):

            for spine in ax.spines.values():
                spine.set_visible(False)

        # ====================================
        # REMOVE TICKS
        # ====================================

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

        # ====================================
        # LEGEND
        # ====================================

        h1, l1 = self.ax1.get_legend_handles_labels()
        h2, l2 = self.ax2.get_legend_handles_labels()

        self.ax1.legend(
            h2 + h1,
            l2 + l1,
            loc="lower center",
            bbox_to_anchor=(0.5, 1.02),
            ncol=6,
            fontsize=8,
            frameon=False
        )

        # self.figure.tight_layout()

        self.draw_idle()