from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter, MultipleLocator
import numpy as np


class YieldChart(FigureCanvasQTAgg):

    def __init__(self):

        self.fig = Figure(
            figsize=(10, 4),
            constrained_layout=True
        )
        ###tăng khoảng cách cho trục x
        self.fig.set_constrained_layout_pads(
            w_pad=0.1,
            h_pad=0.1,
            hspace=0.1,
            wspace=0.1
        )
        super().__init__(self.fig)
        self.ax1 = self.fig.add_subplot(111)
        self.ax2 = self.ax1.twinx()

    def plot_data(self, data):

        self.ax1.clear()
        self.ax2.clear()

        if not data:
            self.draw_idle()
            return

        ax1 = self.ax1
        ax2 = self.ax2

        eqps = []
        qtys = []
        ppms = []
        yields = []

        for row in data:

            if row[0] == "Total":
                continue

            eqps.append(row[0])
            qtys.append(float(row[1]))
            ppms.append(float(row[4]))

            yield_value = str(row[5]).replace("%", "")
            yields.append(float(yield_value))

        # ==========================================
        # X
        # ==========================================

        x = np.arange(len(eqps))

        # ==========================================
        # IN AREA
        # ==========================================

        ax1.fill_between(
            x,
            qtys,
            alpha=0.25,
            label="In"
        )

        ax1.grid(
            axis="y",
            linestyle="--",
            alpha=0.3
        )

        # ==========================================
        # FAIL PPM BAR
        # ==========================================

        bars = ax1.bar(
            x,
            ppms,
            width=0.35,
            label="Fail PPM"
        )

        for bar in bars:

            value = bar.get_height()

            ax1.text(
                bar.get_x() + bar.get_width() / 2,
                value,
                f"{value:.1f}",
                ha="center",
                va="bottom",
                fontsize=8
            )

        # ==========================================
        # YIELD LINE
        # ==========================================

        ax2.plot(
            x,
            yields,
            marker="o",
            linewidth=2,
            label="Yield"
        )

        for xi, y in zip(x, yields):

            ax2.text(
                xi,
                y + 0.2,
                f"{y:.2f}%",
                ha="center",
                fontsize=9
            )

        # ==========================================
        # X AXIS
        # ==========================================

        ax1.set_xticks(x)
        ax1.set_xticklabels(eqps)

        min_slots = 9

        ax1.set_xlim(
            -0.5,
            max(len(x) - 0.5, min_slots)
        )

        # ==========================================
        # LEFT Y
        # ==========================================

        max_ppm = max(ppms) if ppms else 0

        upper = max(
            200000,
            max_ppm * 1.1
        )

        ax1.set_ylim(
            0,
            upper
        )

        ax1.set_ylabel("PPM")

        ax1.yaxis.set_major_locator(
            MultipleLocator(20000)
        )

        # ==========================================
        # RIGHT Y
        # ==========================================

        ax2.set_ylim(
            90,
            100.5
        )
        ax2.set_ylabel("Yield")
        ax2.yaxis.set_label_position("right")
        ax2.yaxis.tick_right()
        ax2.yaxis.set_ticks_position("right")

        ax2.yaxis.set_major_formatter(
            FuncFormatter(
                lambda x, pos: f"{x:.0f}%"
            )
        )


        # ==========================================
        # REMOVE BORDER
        # ==========================================

        for ax in (ax1, ax2):

            for spine in ax.spines.values():
                spine.set_visible(False)

        # ==========================================
        # REMOVE TICKS
        # ==========================================

        for ax in (ax1, ax2):

            ax.tick_params(
                axis="both",
                which="both",
                length=0
            )

        # ==========================================
        # LEGEND
        # ==========================================

        lines1, labels1 = ax1.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()

        ax1.legend(
            lines1 + lines2,
            labels1 + labels2,
            loc="upper center",
            bbox_to_anchor=(0.5, 1.15),
            ncol=3,
            frameon=False
        )

        # ax1.tick_params(axis='x', pad=8)

        self.draw_idle()

    def clear_chart(self):

        self.ax1.clear()
        self.ax2.clear()

        self.draw_idle()