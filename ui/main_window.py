import time
import pandas as pd
from PyQt5.QtWidgets import (
    QWidget,
    QGridLayout,
    QTableView,
    QMessageBox,
    QTabWidget,
    QComboBox,
    QListWidget,
    QListWidgetItem,
    QScrollArea,
    QHeaderView,
    QDateEdit,
    QTableWidgetItem,
    QTableWidget,
    QGroupBox,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QCheckBox,
    QTimeEdit,
    QLineEdit,
    QPushButton,
QMenu,
QWidgetAction

)
from PyQt5.QtGui import (
    QStandardItemModel,
    QStandardItem
)
from PyQt5.QtWidgets import QSizePolicy
from PyQt5.QtCore import (
    Qt,
    QTime,
    QItemSelection
)
from PyQt5.QtWidgets import QStyledItemDelegate
from PyQt5.QtCore import QSize
from PyQt5.QtWidgets import QFileDialog
from ultils.excel_chart_exporter import ExcelChartExporter
from workers.import_worker import (
    ImportWorker
)

from services.sqlite_service import (
    SQLiteService
)
from services.auto_import_service import AutoImportService

from ui.table_model import (
    TableModel
)
from widgets.yield_chart import YieldChart
from widgets.yield_chart_daily import YieldChartDaily
from widgets.yield_month_chart import YieldMonthChart
from widgets.handler_zone_chart import HandlerZoneChart
from widgets.handler_zone_chart_daily import HandlerZoneChartDaily
from widgets.slot_yield_chart import SlotYieldChart
from widgets.slot_daily_chart import SlotDailyChart
from widgets.yield_fail_daily_chart import YieldFailDailyChart
from widgets.model_daily_chart import ModelDailyChart
from ui.dialogs.slot_fail_history_dialog import (
    SlotFailHistoryDialog
)
from ui.dialogs.import_dialog import (
    ImportDialog
)
from ui.dialogs.loading_dialog import (
    LoadingDialog
)
from ui.mail_configuration import MailConfiguration
from ui.database_filter_proxy import (
    DatabaseFilterProxyModel
)

from ui.excel_filter_popup import (
    ExcelFilterPopup
)

class ComboBoxDelegate(QStyledItemDelegate):

    def sizeHint(self, option, index):
        return QSize(
            super().sizeHint(option, index).width(),
            28
        )


class MainWindow(QWidget):
    DATABASE_COL_CHECK = 0
    DATABASE_COL_MONTH = 1
    DATABASE_COL_DATE = 2
    DATABASE_COL_LOAD_TIME = 3
    DATABASE_COL_TOTAL_LOTS = 4
    DATABASE_COL_TOTAL_QTY = 5
    def __init__(self):

        super().__init__()

        self.db = SQLiteService()
        self.auto_import_service = AutoImportService()
        self.loading_filters = False

        self.init_ui()
        self.load_filter_values()
        self.load_scrap_filter()
        self.last_filters = None ##luu bo loc lan gan nhat

        self.alarm_page = QWidget()
        self.create_alarm_page()
        self.tabs.addTab(
            self.alarm_page,
            "Alarm"
        )

    def create_label(self, text):

        label = QLabel(text)

        label.setStyleSheet("""
            font-size: 10pt;
        """)

        return label

    def init_ui(self):

        self.resize(
            1400,
            800
        )

        self.setWindowTitle(
            "Yield ARTs App"
        )

        self.btn_load = QPushButton(
            "Import"
        )
        self.btn_export = QPushButton(
            "Export Excel"
        )
        self.btn_apply_filter = QPushButton(
            "Apply Filter"
        )

        # ================BO LOC
        self.cmb_eqp = QComboBox()
        self.cmb_handler = QComboBox()
        self.cmb_zone = QComboBox()
        self.cmb_slot = QComboBox()
        self.cmb_model = QComboBox()
        self.cmb_date = QComboBox()
        self.date_from = QDateEdit()
        self.date_to = QDateEdit()
        self.setStyleSheet("""
            QComboBox {
                background-color: white;
                border: 1px solid #C0C0C0;
                border-radius: 4px;
                padding-left: 5px;
            }
        """)

        for widget in [
            self.date_from,
            self.date_to
        ]:
            widget.setCalendarPopup(True)
            widget.setDisplayFormat("yyyy-MM-dd")
            widget.setMinimumHeight(32)

        self.btn_apply_filter.setMinimumHeight(32)
        self.btn_apply_filter.setStyleSheet("""
            QPushButton {
                background-color: #0078D7;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 5px;
            }
                QPushButton:hover {
                background-color: #1E90FF;
            }

        """)
        self.btn_load.setMinimumHeight(32)
        self.btn_load.setStyleSheet("""
            QPushButton {
                background-color: #0078D7;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 5px;
            }
            QPushButton:hover {
                background-color: #1E90FF;
            }
        """)
        self.btn_export.setMinimumHeight(32)
        self.btn_export.setStyleSheet("""
                    QPushButton {
                        background-color: #0078D7;
                        color: white;
                        border: none;
                        border-radius: 5px;
                        padding: 5px;
                    }
                    QPushButton:hover {
                        background-color: #1E90FF;
                    }
                """)

        self.scrap_filter = QListWidget()
        self.scrap_filter.setMaximumWidth(180)
        self.scrap_filter.setMinimumWidth(150)
        self.scrap_filter.setFixedHeight(100)

        for combo in [
            self.cmb_eqp,
            self.cmb_handler,
            self.cmb_zone,
            self.cmb_slot,
            self.cmb_model,
            self.cmb_date
        ]:
            combo.setMinimumHeight(28)
            combo.setMinimumWidth(200)
            font = combo.font()
            font.setPointSize(9)
            combo.setFont(font)

            combo.setItemDelegate(
                ComboBoxDelegate(combo)
            )
            combo.addItem("All")

        # TẠO LAYOUT CHO BỘ LỌC

        filter_layout = QGridLayout()
        filter_layout.setContentsMargins(
            0, 0, 0, 10
        )

        filter_layout.addWidget(
            self.create_label("Date From"),
            0,
            0
        )

        filter_layout.addWidget(
            self.date_from,
            0,
            1
        )

        filter_layout.addWidget(
            self.create_label("Date To"),
            0,
            2
        )

        filter_layout.addWidget(
            self.date_to,
            0,
            3
        )
        filter_layout.addWidget(
            self.create_label("EQP"),
            0,
            4
        )

        filter_layout.addWidget(
            self.cmb_eqp,
            0,
            5
        )

        filter_layout.addWidget(
            self.create_label("Handler"),
            0,
            6
        )

        filter_layout.addWidget(
            self.cmb_handler,
            0,
            7
        )

        filter_layout.addWidget(
            self.create_label("Zone"),
            1,
            0
        )

        filter_layout.addWidget(
            self.cmb_zone,
            1,
            1
        )

        filter_layout.addWidget(
            self.create_label("Slot"),
            1,
            2
        )

        filter_layout.addWidget(
            self.cmb_slot,
            1,
            3
        )

        filter_layout.addWidget(
            self.create_label("Model"),
            1,
            4
        )

        filter_layout.addWidget(
            self.cmb_model,
            1,
            5
        )

        filter_layout.addWidget(
            self.create_label("Date"),
            1,
            6
        )

        filter_layout.addWidget(
            self.cmb_date,
            1,
            7
        )
        ##ERROR CODE
        filter_layout.addWidget(
            self.create_label("Error Code"),
            0,
            8
        )

        filter_layout.addWidget(
            self.scrap_filter,
            0,
            9,
            3,
            1
        )
        filter_layout.addWidget(
            self.btn_load,
            3,
            0
        )
        filter_layout.addWidget(
            self.btn_export,
            3,
            1
        )

        filter_layout.addWidget(
            self.btn_apply_filter,
            3,
            9
        )

        filter_layout.setHorizontalSpacing(
            15
        )
        filter_layout.setVerticalSpacing(
            20
        )

        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabBar::tab {
                min-width: 100px;
                min-height: 32px;
                padding: 0px 10px;
                background: white;
                border: none;
                }

            QTabBar::tab:selected {
                border-bottom: 3px solid #0078D7;
                font-weight: bold;
            }
        """)
        # =====================
        # TABS INPUT
        self.input_table = QTableView()

        ##=====SUMMARY
        self.summary_title = QLabel()
        self.summary_table = QTableView()
        self.ppm_title = QLabel()
        self.ppm_title.setStyleSheet(
            """
            font-weight: bold;
            font-size: 14px;
            """
        )
        self.ppm_table = QTableView()

        # ==========================
        # ANALYZE TAB
        # ==========================

        self.analyze_page = QWidget()
        self.analyze_layout = QVBoxLayout()

        # Yield ARTs table
        self.analyze_title = QLabel("Yield ARTs machine on month")
        self.analyze_title.setStyleSheet(
            """
            font-size: 14px;
            font-weight: bold;
            """
        )
        self.analyze_table = QTableView()
        self.analyze_table.setMinimumHeight(450)

        self.analyze_layout.addWidget(
            self.analyze_title
        )

        self.chart = YieldChart()
        self.chart.setMinimumHeight(450)

        row_layout = QHBoxLayout()

        row_layout.addWidget(
            self.chart,
            5
        )
        row_layout.addWidget(
            self.analyze_table,
            2
        )

        self.analyze_row_widget = QWidget()
        self.analyze_row_widget.setLayout(
            row_layout
        )

        self.analyze_layout.addWidget(
            self.analyze_row_widget
        )

        ###BIEU DO HIEN THI LOI PPM CUA NGAY DUOC CHON
        self.daily_title = QLabel(
            "Yield ARTs machine on day"
        )
        self.daily_title.setStyleSheet(
            """
            font-size:14px;
            font-weight:bold;
            """
        )

        self.daily_table = QTableView()
        self.daily_chart = YieldChartDaily()
        self.daily_chart.setMinimumHeight(450)

        daily_row_layout = QHBoxLayout()
        daily_row_layout.addWidget(
            self.daily_chart,
            5
        )

        daily_row_layout.addWidget(
            self.daily_table,
            2
        )

        self.daily_row_widget = QWidget()

        self.daily_row_widget.setLayout(
            daily_row_layout
        )

        self.analyze_layout.addWidget(
            self.daily_title
        )

        self.analyze_layout.addWidget(
            self.daily_row_widget
        )

        self.analyze_page.setLayout(
            self.analyze_layout
        )

        # ===================================
        # BIEU DO MA LOI THANG
        # ===================================
        self.ppm_monitor_title = QLabel(
            "Yield ARTs By EQP"
        )

        self.ppm_monitor_title.setStyleSheet(
            """
            font-size:14px;
            font-weight:bold;
            """
        )

        self.ppm_monitor_chart = YieldMonthChart()

        self.ppm_monitor_chart.setMinimumHeight(450)

        self.analyze_layout.addWidget(
            self.ppm_monitor_title
        )

        self.analyze_layout.addWidget(
            self.ppm_monitor_chart
        )

        ###BIEU DO CHO 4 HANDLER
        self.handler_monitor_groups = []  ###tạo cho 4 Handler
        for handler_no in range(1, 5):
            title = QLabel(
                f"Yield ARTs By Handler {handler_no}"
            )

            title.setStyleSheet(
                """
                font-size:14px;
                font-weight:bold;
                """
            )

            chart = YieldMonthChart()

            chart.setMinimumHeight(
                450
            )

            self.analyze_layout.addWidget(
                title
            )

            self.analyze_layout.addWidget(
                chart
            )

            self.handler_monitor_groups.append(
                {
                    "handler": handler_no,
                    "title": title,
                    "chart": chart
                }
            )
        #### SLOT ON MONTH TABLE
        self.slot_yield_title = QLabel(
            "Yield Slot On Month"
        )

        self.slot_yield_table = QTableView()

        self.analyze_layout.addWidget(
            self.slot_yield_title
        )
        self.slot_yield_title.setStyleSheet(
            """
            font-size:14px;
            font-weight:bold;
            """
        )

        self.analyze_layout.addWidget(
            self.slot_yield_table
        )
        ###SLOT ON MONTH BIEU DO

        self.slot_yield_chart = SlotYieldChart()
        self.slot_yield_chart_title = QLabel(
            "Yield Slot On Month"
        )

        self.slot_yield_chart_title.setStyleSheet(
            """
            font-size:14px;
            font-weight:bold;
            """
        )

        self.slot_chart_scroll = QScrollArea()

        self.slot_chart_scroll.setWidget(
            self.slot_yield_chart
        )

        self.slot_chart_scroll.setWidgetResizable(
            False
        )

        self.slot_chart_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAsNeeded
        )

        self.slot_chart_scroll.setVerticalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )
        self.slot_chart_scroll.setFixedHeight(
            550
        )
        self.analyze_layout.addWidget(
            self.slot_yield_chart_title
        )
        self.analyze_layout.addWidget(
            self.slot_chart_scroll
        )

        ###table cho slot on daily
        self.slot_daily_title = QLabel(
            "Yield Slot On Day"
        )
        self.slot_daily_title.setStyleSheet(
            """
            font-size:14px;
            font-weight:bold;
            """
        )

        self.slot_daily_table = QTableView()

        self.analyze_layout.addWidget(
            self.slot_daily_title
        )

        self.analyze_layout.addWidget(
            self.slot_daily_table
        )
        self.slot_daily_table.setFixedHeight(
            160
        )

        ###BIEU DO SLOT ON DAY
        self.slot_daily_chart = SlotYieldChart()
        self.slot_daily_chart_title = QLabel("Yield Slot On Day")

        self.slot_daily_chart_title.setStyleSheet(
            """
            font-size:14px;
            font-weight:bold;
            """
        )

        self.analyze_layout.addWidget(
            self.slot_daily_chart_title
        )

        self.slot_daily_chart_scroll = QScrollArea()

        self.slot_daily_chart_scroll.setWidget(
            self.slot_daily_chart
        )

        self.slot_daily_chart_scroll.setWidgetResizable(
            False
        )

        self.slot_daily_chart_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAsNeeded
        )

        self.slot_daily_chart_scroll.setVerticalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )

        self.slot_daily_chart_scroll.setFixedHeight(
            550
        )

        self.analyze_layout.addWidget(
            self.slot_daily_chart_scroll
        )

        ####TABLE 1 SLOT TUNG NGAY TRONG THANG
        self.slot_daily_analyze = QLabel("Yield Slot On Day")
        self.slot_daily_total_label = QLabel()

        self.slot_daily_total_label.setStyleSheet(
            """
            font-size:14px;
            font-weight:bold;
            """
        )
        self.slot_daily_analyze.setStyleSheet(
            """
            font-size:14px;
            font-weight:bold;
            """
        )
        self.analyze_layout.addWidget(
            self.slot_daily_analyze
        )
        self.analyze_layout.addWidget(
            self.slot_daily_total_label
        )
        self.slot_daily_analysis_table = QTableView()
        self.slot_daily_analysis_table.setFixedHeight(720)

        self.analyze_layout.addWidget(
            self.slot_daily_analysis_table
        )
        ###BIEU DO 1 SLOT TUNG NGAY TRONG THANG
        self.yield_slot_chart = SlotDailyChart()
        self.yield_slot_chart_title = QLabel("Yield Slot On Day")
        self.yield_slot_chart_title.setStyleSheet(
            """
            font-size:14px;
            font-weight:bold;
            """
        )

        self.yield_slot_chart.setFixedHeight(
            450
        )
        self.analyze_layout.addWidget(
            self.yield_slot_chart_title
        )

        self.analyze_layout.addWidget(
            self.yield_slot_chart
        )
        ###HIEN THI MA LOI TAT CA THIET BI TUNG NGAY TRONG THANG
        self.yield_fail_daily_title = QLabel(
            "Yield Fail Qty Daily"
        )

        self.yield_fail_daily_title.setStyleSheet(
            """
            font-size:14px;
            font-weight:bold;
            """
        )

        self.yield_fail_daily_table = QTableView()
        self.yield_fail_daily_table.setFixedHeight(790)

        self.analyze_layout.addWidget(
            self.yield_fail_daily_title
        )

        self.analyze_layout.addWidget(
            self.yield_fail_daily_table
        )
        ####BIEU DO MA LOI TAT CA THIET BI TUNG NGAY TRONG THANG
        self.yield_fail_daily_chart_title = QLabel(
            "Yield Fail Qty Daily Chart"
        )

        self.yield_fail_daily_chart_title.setStyleSheet(
            """
            font-size:14px;
            font-weight:bold;
            """
        )

        self.yield_fail_daily_chart = YieldFailDailyChart()
        self.yield_fail_daily_chart.setFixedHeight(
            450
        )
        self.analyze_layout.addWidget(
            self.yield_fail_daily_chart_title
        )

        self.analyze_layout.addWidget(
            self.yield_fail_daily_chart
        )

        ####THONG KE TUNG MA SAN PHAM TREN TUNG THIET BI
        self.model_daily_title = QLabel(
            "Model Daily Summary"
        )

        self.model_daily_title.setStyleSheet(
            """
            font-size:14px;
            font-weight:bold;
            """
        )

        self.model_daily_table = QTableView()
        self.model_daily_table.setFixedHeight(790)
        self.analyze_layout.addWidget(
            self.model_daily_title
        )

        self.analyze_layout.addWidget(
            self.model_daily_table
        )
        ####BIEU DO CHO TUNG MODEL
        self.model_daily_chart = ModelDailyChart()
        self.model_daily_chart_title = QLabel( "Model Daily Summary")
        self.model_daily_chart_title.setStyleSheet(
            """
            font-size:14px;
            font-weight:bold;
            """
        )
        self.analyze_layout.addWidget(
            self.model_daily_chart_title
        )
        self.analyze_layout.addWidget(
            self.model_daily_chart
        )

        self.model_daily_chart.setFixedHeight(
            450
        )

        # Scroll bar cho tab analyze
        self.analyze_scroll = QScrollArea()

        self.analyze_scroll.setWidgetResizable(
            True
        )

        self.analyze_scroll.setWidget(
            self.analyze_page
        )

        self.chart.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Fixed
        )
        self.tabs.addTab(
            self.analyze_scroll,
            "Analyze"
        )

        ####==========TAB HANDLER
        ###TẠO CHO CẢ TABLE VÀ CHART
        self.handler_page = QWidget()

        handler_layout = QVBoxLayout()

        self.handler_groups = []

        for handler_no in range(1, 5):

            # ==========================
            # Titles
            # ==========================

            monthly_title = QLabel()
            daily_title = QLabel()

            title_style = """
                font-weight: bold;
                font-size: 12px;
            """

            monthly_title.setStyleSheet(title_style)
            daily_title.setStyleSheet(title_style)

            # ==========================
            # Monthly Widgets
            # ==========================

            monthly_table = QTableView()
            monthly_chart = HandlerZoneChart()

            # ==========================
            # Daily Widgets
            # ==========================

            daily_table = QTableView()
            # daily_chart = HandlerZoneChart()
            daily_chart = HandlerZoneChartDaily()

            # ==========================
            # Fixed Height
            # ==========================

            HEIGHT = 350

            monthly_table.setFixedHeight(HEIGHT)
            monthly_chart.setFixedHeight(HEIGHT)

            daily_table.setFixedHeight(HEIGHT)
            daily_chart.setFixedHeight(HEIGHT)

            # ==========================
            # Table Settings
            # ==========================

            for table in [monthly_table, daily_table]:
                table.setVerticalScrollBarPolicy(
                    Qt.ScrollBarAlwaysOff
                )

                table.setHorizontalScrollBarPolicy(
                    Qt.ScrollBarAlwaysOff
                )

            # ==========================
            # Monthly Block
            # ==========================

            monthly_block = QVBoxLayout()

            monthly_block.addWidget(
                monthly_title
            )

            monthly_row = QHBoxLayout()

            monthly_row.addWidget(
                monthly_table,
                2
            )

            monthly_row.addWidget(
                monthly_chart,
                6
            )

            monthly_block.addLayout(
                monthly_row
            )

            # ==========================
            # Daily Block
            # ==========================

            daily_block = QVBoxLayout()

            daily_block.addWidget(
                daily_title
            )

            daily_row = QHBoxLayout()

            daily_row.addWidget(
                daily_table,
                2
            )

            daily_row.addWidget(
                daily_chart,
                6
            )

            daily_block.addLayout(
                daily_row
            )

            # ==========================
            # Main Row
            # ==========================

            main_row = QHBoxLayout()

            main_row.addLayout(
                monthly_block,
                1
            )

            main_row.addLayout(
                daily_block,
                1
            )

            handler_layout.addLayout(
                main_row
            )

            handler_layout.addSpacing(
                20
            )

            # ==========================
            # Save Widgets
            # ==========================

            self.handler_groups.append(
                {
                    "handler": handler_no,

                    "monthly_title": monthly_title,
                    "monthly_table": monthly_table,
                    "monthly_chart": monthly_chart,

                    "daily_title": daily_title,
                    "daily_table": daily_table,
                    "daily_chart": daily_chart
                }
            )

        handler_layout.addStretch()

        self.handler_page.setLayout(
            handler_layout
        )

        # ==========================
        # Scroll Area
        # ==========================

        self.handler_scroll = QScrollArea()

        self.handler_scroll.setWidgetResizable(
            True
        )

        self.handler_scroll.setWidget(
            self.handler_page
        )

        self.tabs.addTab(
            self.handler_scroll,
            "Handler"
        )

        ####========TAB SUMMARY
        self.summary_page = QWidget()

        summary_layout = QVBoxLayout()

        self.summary_title.setStyleSheet(
            """
            font-weight: bold;
            font-size: 12px;
            """
        )

        summary_layout.addWidget(
            self.summary_title
        )

        summary_layout.addWidget(
            self.summary_table
        )

        summary_layout.addWidget(
            self.ppm_title
        )

        summary_layout.addWidget(
            self.ppm_table
        )

        self.handler_summary_groups = []
        for handler_no in range(1, 5):
            handler_title = QLabel(
                f"Handler {handler_no}"
            )

            handler_title.setStyleSheet(
                """
                font-size: 12px;
                font-weight: bold;
                """
            )

            error_title = QLabel()
            error_title.setStyleSheet(
                """
                font-weight: bold;
                font-size: 12px;
                """
            )

            ppm_title = QLabel()
            ppm_title.setStyleSheet(
                """
                font-weight: bold;
                font-size: 12px;
                """
            )

            error_table = QTableView()

            ppm_table = QTableView()

            summary_layout.addWidget(
                handler_title
            )

            summary_layout.addWidget(
                error_title
            )

            summary_layout.addWidget(
                error_table
            )

            summary_layout.addWidget(
                ppm_title
            )

            summary_layout.addWidget(
                ppm_table
            )

            summary_layout.addSpacing(
                20
            )

            self.handler_summary_groups.append(
                {
                    "error_title": error_title,
                    "error_table": error_table,
                    "ppm_title": ppm_title,
                    "ppm_table": ppm_table
                }
            )

        self.summary_page.setLayout(
            summary_layout
        )
        scroll = QScrollArea()

        scroll.setWidgetResizable(
            True
        )

        scroll.setWidget(
            self.summary_page
        )

        self.tabs.addTab(
            scroll,
            "Summary"
        )

        layout = QVBoxLayout()

        ####==========TAB DATABASE MANAGEMENT
        self.database_page = QWidget()

        self.create_database_page()

        self.tabs.addTab(
            self.database_page,
            "Database Management"
        )

        layout.addLayout(
            filter_layout
        )

        layout.addWidget(
            self.tabs
        )

        self.setLayout(layout)

        ###TAB MAIL CONFIGURATION
        self.mail_config = MailConfiguration()
        # ===== MAIL CONFIGURATION =====
        self.tabs.addTab(
            self.mail_config,
            "Mail Configuration"
        )
        ####LOAD TRUC TIEP FILE LOG (FOLDER)
        self.btn_load.clicked.connect(
            self.import_logs
        )

        ###=======SU DUNG NUT DE APPLY BO LOC
        self.btn_apply_filter.clicked.connect(
            self.apply_all_filters
        )
        self.btn_export.clicked.connect(
            self.export_excel
        )

        self.date_from.dateChanged.connect(
            self.load_filter_dates
        )

        self.date_to.dateChanged.connect(
            self.load_filter_dates
        )
        # self.tabs.addTab(
        #     self.input_table,
        #     "Input"
        # )

    ##HAM DO THOI GIAN
    def benchmark(
            self,
            name,
            func,
            *args,
            **kwargs
    ):
        """
        Đo thời gian chạy của một hàm
        """

        start = time.perf_counter()

        result = func(*args, **kwargs)

        elapsed = time.perf_counter() - start

        print(f"{name:<35} {elapsed:>8.3f}s")

        return result


    ###LOAD FOLDRE CHUA FILE LOG
    def import_logs(self):

        dialog = ImportDialog()

        if not dialog.exec_():
            return

        self.worker = ImportWorker(
            dialog.selected_folder,
            dialog.selected_date
        )
        self.loading_dialog = LoadingDialog()

        self.loading_dialog.show()

        self.worker.finished.connect(
            self.import_finished
        )

        self.worker.error.connect(
            self.import_error
        )

        self.worker.start()

    def import_finished(self):

        if self.loading_dialog:
            self.loading_dialog.close()

        self.load_table()

    def import_error(
            self,
            message
    ):

        if self.loading_dialog:
            self.loading_dialog.close()

        self.show_error(
            message
        )

    def load_table(self):

        ##khong hien thi du lieu len input
        # data = self.db.get_all_data()
        #
        # headers = self.db.get_headers()
        #
        # model = TableModel(
        #     data,
        #     headers
        # )
        # self.input_table.setModel(model)

        self.db.clear_cache()
        self.loading_filters = True
        self.load_filter_values()
        self.load_filter_dates()
        self.load_scrap_filter()
        self.loading_filters = False
        ##tab analyze
        self.load_analyze_table()  # chua cho hien thi
        QMessageBox.information(
            self,
            "Done",
            "Import Success"
        )

    ####LOAD DỮ LIỆU CHO BỘ LỌC
    def load_filter_values(self):

        self.cmb_eqp.blockSignals(True)
        self.cmb_eqp.clear()
        self.cmb_handler.clear()
        self.cmb_zone.clear()
        self.cmb_slot.clear()
        self.cmb_model.clear()
        self.cmb_date.clear()

        self.cmb_eqp.addItem("Chọn EQP")
        self.cmb_handler.addItem("Chọn Handler")
        self.cmb_zone.addItem("Chọn Zone")
        self.cmb_slot.addItem("Chọn Slot")
        self.cmb_model.addItem("Chọn Model")
        self.cmb_date.addItem("Chọn ngày")

        self.cmb_eqp.addItems(
            self.db.get_distinct_values(
                "EQP"
            )
        )

        self.cmb_handler.addItems(
            self.db.get_distinct_values(
                "Handler"
            )
        )

        self.cmb_zone.addItems(
            self.db.get_distinct_values(
                "ZONE"
            )
        )

        self.cmb_slot.addItems(
            self.db.get_distinct_values(
                "SLOT"
            )
        )

        self.cmb_model.addItems(
            self.db.get_distinct_values(
                "Model"
            )
        )

        self.cmb_eqp.blockSignals(False)

    ##LOAD dữ liệu cho mã lỗi
    def load_scrap_filter(self):
        self.scrap_filter.blockSignals(True)
        self.scrap_filter.clear()

        codes = self.db.get_scrap_codes()

        for code in codes:
            item = QListWidgetItem(code)

            item.setCheckState(
                0
            )

            self.scrap_filter.addItem(
                item
            )
        self.scrap_filter.blockSignals(False)

    def show_error(
            self,
            msg
    ):

        QMessageBox.critical(
            self,
            "Error",
            msg
        )

    ###HAM APPLY FILTER
    def get_current_filters(self):

        return {
            "eqp": self.cmb_eqp.currentText().strip(),
            "handler": self.cmb_handler.currentText().strip(),
            "zone": self.cmb_zone.currentText().strip(),
            "slot": self.cmb_slot.currentText().strip(),
            "model": self.cmb_model.currentText().strip(),
            "date": self.cmb_date.currentText().strip(),
            "date_from": self.date_from.date().toString("yyyyMMdd"),
            "date_to": self.date_to.date().toString("yyyyMMdd"),
            "scraps": tuple(sorted(self.get_selected_scrap_codes()))
        }
    ##ham so sanh thay doi
    def get_filter_changes(self):

        current = self.get_current_filters()

        if self.last_filters is None:

            changes = {
                "eqp": True,
                "handler": True,
                "zone": True,
                "slot": True,
                "model": True,
                "date": True,
                "date_range": True,
                "scraps": True,
            }

        else:

            last = self.last_filters

            changes = {
                "eqp": current["eqp"] != last["eqp"],
                "handler": current["handler"] != last["handler"],
                "zone": current["zone"] != last["zone"],
                "slot": current["slot"] != last["slot"],
                "model": current["model"] != last["model"],
                "date": current["date"] != last["date"],
                "date_range": (
                        current["date_from"] != last["date_from"]
                        or
                        current["date_to"] != last["date_to"]
                ),
                "scraps": current["scraps"] != last["scraps"],
            }

        self.last_filters = current

        return changes

    def changed(
            self,
            changes,
            *filters
    ):

        return any(
            changes[f]
            for f in filters
        )

    def apply_all_filters(self):

        if not self.validate_date_range():
            return

        changes = self.get_filter_changes()

        ##tinh thoi gian chay
        print("\n" + "=" * 60)
        print("BENCHMARK APPLY FILTER")
        print("=" * 60)

        total_start = time.perf_counter()

        # ======================================================
        # Summary
        # ======================================================

        if self.changed(changes, "eqp", "date_range"):
            self.benchmark(
                "load_summary_table",
                self.load_summary_table
            )

        # ======================================================
        # Handler Summary
        # ======================================================

        if self.changed(changes, "eqp", "date_range"):
            self.benchmark(
                "load_handler_summary_tables",
                self.load_handler_summary_tables
            )
        # ======================================================
        # Daily Analyze
        # ======================================================

        if self.changed(changes, "date"):
            self.benchmark(
                "load_daily_analyze_table",
                self.load_daily_analyze_table
            )

        # ======================================================
        # PPM
        # ======================================================

        if self.changed(changes, "eqp", "date_range", "scraps"):
            self.benchmark(
                "load_ppm_monitor_chart",
                self.load_ppm_monitor_chart
            )

        # ======================================================
        # Handler Monitor
        # ======================================================

        if self.changed(
                changes,
                "eqp",
                "date",
                "date_range",
                "scraps"
        ):
            self.benchmark(
                "load_handler_monitor_chart",
                self.load_handler_monitor_chart
            )
            self.benchmark(
                "load_handler_data",
                self.load_handler_data
            )

        # ======================================================
        # Monthly Analyze
        # ======================================================

        if self.changed(changes, "date_range"):
            self.benchmark(
                "load_analyze_table",
                self.load_analyze_table
            )

        # ======================================================
        # Slot Yield
        # ======================================================

        if self.changed(
                changes,
                "eqp",
                "handler",
                "zone",
                "date_range"
        ):
            self.benchmark(
                "load_slot_yield_table",
                self.load_slot_yield_table
            )
            self.benchmark(
                "load_slot_yield_chart",
                self.load_slot_yield_chart
            )

        # ======================================================
        # Slot Daily
        # ======================================================

        if self.changed(
                changes,
                "eqp",
                "handler",
                "zone",
                "date"
        ):
            self.benchmark(
                "load_slot_daily_table",
                self.load_slot_daily_table
            )
            self.benchmark(
                "load_slot_daily_chart",
                self.load_slot_daily_chart
            )

        # ======================================================
        # Slot Daily Analysis
        # ======================================================

        if self.changed(
                changes,
                "eqp",
                "handler",
                "zone",
                "slot",
                "date_range"
        ):
            self.benchmark(
                "load_slot_daily_analysis_table",
                self.load_slot_daily_analysis_table
            )

        # ======================================================
        # Yield Slot Chart
        # ======================================================

        if self.changed(
                changes,
                "eqp",
                "handler",
                "zone",
                "slot",
                "date_range",
                "scraps"
        ):
            self.benchmark(
                "load_yield_slot_chart",
                self.load_yield_slot_chart
            )

        # ======================================================
        # Yield Fail
        # ======================================================
        if self.changed(
                changes,
                "date_range",
                "scraps"
        ):
            self.benchmark(
                "load_yield_fail_daily_table",
                self.load_yield_fail_daily_table
            )
            self.benchmark(
                "load_yield_fail_daily_chart",
                self.load_yield_fail_daily_chart
            )

        # ======================================================
        # Model
        # ======================================================
        if self.changed(
                changes,
                "model",
                "eqp",
                "handler",
                "zone",
                "slot",
                "date_range",
                "scraps"
        ):
            self.benchmark(
                "load_model_daily_table",
                self.load_model_daily_table
            )
            self.benchmark(
                "load_model_daily_chart",
                self.load_model_daily_chart
            )

        # ======================================================
        # Alarm
        # ======================================================
        if self.changed(
                changes,
                "date",
                "date_range"
        ):
            self.benchmark(
                "Alarm",
                self.load_alarm_data
            )

        total = time.perf_counter() - total_start

        print("-" * 60)
        print(f"{'TOTAL':<35} {total:>8.3f}s")
        print("=" * 60)

        self.date_to_selected = True

    ####HAM LAY KHOANG NGAY CHO BO LOC NGAY
    def get_date_range(self):

        date_from = (
            self.date_from.date()
            .toString("yyyyMMdd")
        )

        date_to = (
            self.date_to.date()
            .toString("yyyyMMdd")
        )

        return date_from, date_to

    def validate_date_range(self):

        date_from = self.date_from.date()
        date_to = self.date_to.date()

        if date_from.year() == 2000:
            QMessageBox.warning(
                self,
                "Warning",
                "Please select Date From"
            )
            return False

        if date_to.year() == 2000:
            QMessageBox.warning(
                self,
                "Warning",
                "Please select Date To"
            )
            return False

        if date_from > date_to:
            QMessageBox.warning(
                self,
                "Warning",
                "Date From must <= Date To"
            )
            return False

        return True

    def load_filter_dates(self):

        date_from, date_to = (
            self.get_date_range()
        )

        dates = self.db.get_dates_in_range(
            date_from,
            date_to
        )

        self.cmb_date.blockSignals(True)

        self.cmb_date.clear()

        self.cmb_date.addItem(
            "Chọn ngày"
        )

        self.cmb_date.addItems(
            dates
        )

        self.cmb_date.blockSignals(False)


    #######TAB SUMMARY##########
    ####LOAD DU LIEU SUMMARY CUA CA THANG
    def load_summary_table(self):

        eqp = self.cmb_eqp.currentText()
        date_from, date_to = self.get_date_range()
        if eqp in ["", "Chọn EQP"]:
            self.summary_title.setText(
                "Daily Yield & Error Summary by EQP"
            )

            self.ppm_title.setText(
                "Daily Error PPM Summary by EQP"
            )

            empty_headers = [
                "Date",
                "In",
                "Out",
                "Fail",
                "Cum Yield"
            ]

            self.summary_table.setModel(
                TableModel(
                    [],
                    empty_headers
                )
            )

            self.ppm_table.setModel(
                TableModel(
                    [],
                    empty_headers
                )
            )

            self.summary_table.setFixedHeight(400)

            self.ppm_table.setFixedHeight(400)

            return

        self.summary_title.setText(
            f"Daily Yield & Error Summary by EQP | EQP = {eqp}"
        )

        if eqp in [
            "",
            "Chọn EQP"
        ]:
            return

        headers = self.db.get_summary_headers()

        data = self.db.get_summary_data(
            eqp,
            date_from,
            date_to
        )

        model = TableModel(
            data,
            headers,
            highlight_errors=True
        )

        self.summary_table.setModel(
            model
        )
        self.summary_table.resizeRowsToContents()

        height = (
                self.summary_table.horizontalHeader().height()
                +
                self.summary_table.rowHeight(0)
                * len(data)
                + 5
        )

        self.summary_table.setFixedHeight(
            height
        )

        self.summary_table.resizeColumnsToContents()
        self.summary_table.verticalHeader().setDefaultSectionSize(
            18
        )
        self.summary_table.setVerticalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )

        self.summary_table.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )

        ####PPM
        self.ppm_title.setText(
            f"Daily Error PPM Summary by EQP | EQP = {eqp}"
        )
        ppm_headers = self.db.get_ppm_headers()

        ppm_data = self.db.get_ppm_summary_data(
            data
        )

        self.ppm_table.setModel(
            TableModel(
                ppm_data,
                ppm_headers,
                highlight_errors=True
            )
        )

        self.ppm_table.resizeColumnsToContents()
        self.ppm_table.verticalHeader().setDefaultSectionSize(
            18
        )
        self.ppm_table.setVerticalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )

        self.ppm_table.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )
        self.ppm_table.resizeRowsToContents()

        height = (
                self.ppm_table.horizontalHeader().height()
                +
                self.ppm_table.rowHeight(0)
                * len(ppm_data)
                + 5
        )

        self.ppm_table.setFixedHeight(
            height
        )

    ####LOAD DU LIEU TAB SUMMARY (4 HANDLER)
    def load_handler_summary_tables(self):

        eqp = self.cmb_eqp.currentText()
        date_from, date_to = self.get_date_range()
        if eqp in ["", "Chọn EQP"]:

            headers = [
                "Date",
                "In",
                "Out",
                "Fail",
                "Cum Yield"
            ]

            for handler_no in range(1, 5):
                group = self.handler_summary_groups[
                    handler_no - 1
                    ]

                group["error_title"].setText("")
                group["ppm_title"].setText("")

                group["error_table"].setModel(
                    TableModel(
                        [],
                        headers
                    )
                )

                group["ppm_table"].setModel(
                    TableModel(
                        [],
                        headers
                    )
                )

                group["error_table"].setFixedHeight(400)
                group["ppm_table"].setFixedHeight(400)

            return

        headers = self.db.get_summary_headers()

        for handler_no in range(1, 5):
            group = self.handler_summary_groups[
                handler_no - 1
                ]

            group["error_title"].setText(
                f"Handler {handler_no} Daily Error Summary | EQP = {eqp}"
            )

            error_data = self.db.get_handler_summary_data(
                eqp,
                handler_no,
                date_from,
                date_to
            )

            ppm_data = self.db.get_handler_ppm_summary_data(
                error_data
            )

            group["error_table"].setModel(
                TableModel(
                    error_data,
                    headers,
                    highlight_errors=True
                )
            )

            group["error_table"].resizeColumnsToContents()
            group["error_table"].resizeRowsToContents()

            error_height = (
                    group["error_table"].horizontalHeader().height()
                    +
                    group["error_table"].rowHeight(0)
                    * len(error_data)
                    + 5
            )

            group["error_table"].setFixedHeight(
                error_height
            )

            group["ppm_title"].setText(
                f"Handler {handler_no} Daily PPM Summary | EQP = {eqp}"
            )

            group["ppm_table"].setModel(
                TableModel(
                    ppm_data,
                    headers,
                    highlight_errors=True

                )
            )

            group["ppm_table"].resizeColumnsToContents()
            group["ppm_table"].resizeRowsToContents()

            ppm_height = (
                    group["ppm_table"].horizontalHeader().height()
                    +
                    group["ppm_table"].rowHeight(0)
                    * len(ppm_data)
                    + 5
            )

            group["ppm_table"].setFixedHeight(
                ppm_height
            )


    ####========TAB HANDLER
    ###HIEN THI BIEU DO VA DU LIEU CHO MONTHLY VA DAILY TUNG HANDLER
    def load_handler_data(self):

        if self.loading_filters:
            return

        eqp = self.cmb_eqp.currentText()

        date = self.cmb_date.currentText()

        date_from, date_to = self.get_date_range()

        headers = [
            "Zone",
            "In",
            "Pass",
            "Fail",
            "Yield"
        ]

        # ==========================
        # CLEAR
        # ==========================

        if eqp in ["", "Chọn EQP"]:

            for group in self.handler_groups:
                group["monthly_table"].setModel(
                    TableModel([], headers)
                )

                group["daily_table"].setModel(
                    TableModel([], headers)
                )

                group["monthly_title"].setText("")
                group["daily_title"].setText("")

                group["monthly_chart"].clear_chart()
                group["daily_chart"].clear_chart()

            return

        # ==========================
        # LOAD DATA
        # ==========================

        for group in self.handler_groups:

            print(f"\n========== Handler {group['handler']} ==========")

            handler_no = group["handler"]

            # ======================================
            # MONTHLY DATA
            # ======================================

            start = time.perf_counter()

            monthly_data = self.db.get_handler_monthly_summary(
                eqp,
                handler_no,
                date_from,
                date_to
            )

            print(
                f"SQL Monthly               : {time.perf_counter() - start:.3f}s"
            )

            start = time.perf_counter()

            monthly_title = (
                f"Handler {handler_no} Zone Yield Monitoring on month | EQP: {eqp}"
            )

            group["monthly_title"].setText(monthly_title)

            # dùng cho export Excel
            group["monthly_chart"].export_title = monthly_title


            print(
                f"Set Monthly Title         : {time.perf_counter() - start:.3f}s"
            )

            # ================= TABLE =================

            start = time.perf_counter()

            group["monthly_table"].setModel(
                TableModel(
                    monthly_data,
                    headers
                )
            )

            print(
                f"Monthly setModel          : {time.perf_counter() - start:.3f}s"
            )

            start = time.perf_counter()

            group["monthly_table"].resizeColumnsToContents()
            group["monthly_table"].resizeRowsToContents()

            print(
                f"Monthly resize            : {time.perf_counter() - start:.3f}s"
            )

            monthly_table = group["monthly_table"]

            start = time.perf_counter()

            monthly_height = (
                    monthly_table.horizontalHeader().height()
                    + monthly_table.horizontalHeader().height()
            )

            for row in range(
                    monthly_table.model().rowCount()
            ):
                monthly_height += monthly_table.rowHeight(
                    row
                )

            monthly_table.setFixedHeight(
                monthly_height
            )

            monthly_table.verticalHeader().setSectionResizeMode(
                QHeaderView.Stretch
            )

            print(
                f"Monthly layout            : {time.perf_counter() - start:.3f}s"
            )

            # ================= CHART =================

            start = time.perf_counter()

            group["monthly_chart"].plot_data(
                monthly_data
            )

            print(
                f"Monthly chart             : {time.perf_counter() - start:.3f}s"
            )

            # ======================================
            # DAILY DATA
            # ======================================

            start = time.perf_counter()

            if date in ["", "Chọn ngày"]:

                daily_data = []

                daily_title = (
                    f"Handler {handler_no} Zone Yield Monitoring on day"
                )

                group["daily_title"].setText(daily_title)

                # dùng cho export Excel
                group["daily_chart"].export_title = daily_title

                group["daily_chart"].clear_chart()

            else:

                daily_data = self.db.get_handler_daily_summary(
                    eqp,
                    handler_no,
                    date
                )


                daily_title = (
                    f"Handler {handler_no} Zone Yield Monitoring on day | EQP: {eqp} & Date: {date}"
                )

                group["daily_title"].setText(daily_title)

                # dùng cho export Excel
                group["daily_chart"].export_title = daily_title

                group["daily_chart"].plot_data(
                    daily_data
                )

            print(
                f"Daily SQL + Chart         : {time.perf_counter() - start:.3f}s"
            )

            # ================= TABLE =================

            start = time.perf_counter()

            group["daily_table"].setModel(
                TableModel(
                    daily_data,
                    headers
                )
            )

            print(
                f"Daily setModel            : {time.perf_counter() - start:.3f}s"
            )

            start = time.perf_counter()

            group["daily_table"].resizeColumnsToContents()
            group["daily_table"].resizeRowsToContents()

            print(
                f"Daily resize              : {time.perf_counter() - start:.3f}s"
            )

            daily_table = group["daily_table"]

            start = time.perf_counter()

            daily_table.setFixedHeight(
                monthly_height
            )

            daily_table.verticalHeader().setSectionResizeMode(
                QHeaderView.Stretch
            )

            print(
                f"Daily layout              : {time.perf_counter() - start:.3f}s"
            )

    #####=======TAB ANALYZE
    ###LOAD HIEU SUAT CAC MAY CA THANG
    ##them xuat excel
    def load_analyze_table(self):

        date_from, date_to = self.get_date_range()

        headers = self.db.get_monthly_eqp_headers()

        data = self.db.get_monthly_eqp_summary(
            date_from,
            date_to
        )

        self.analyze_table.setModel(
            TableModel(data, headers)
        )
        self.analyze_table.resizeColumnsToContents()

        # ===== CHART 1 =====
        title_1 = "Yield ARTs machine on month"

        self.analyze_title.setText(title_1)

        # gắn metadata export
        self.chart.export_title = title_1

        self.chart.plot_data(data)

        self.chart.setMinimumHeight(450)
        self.chart.setMaximumHeight(450)

        self.analyze_row_widget.setFixedHeight(450)

    ###LOAD HIEU SUAT CUA NGAY DUOC CHON
    def load_daily_analyze_table(self):

        date = self.cmb_date.currentText()

        headers = self.db.get_monthly_eqp_headers()

        # ===== CASE KHÔNG CHỌN NGÀY =====
        if date in ["", "Chọn ngày"]:
            title = "Yield ARTs machine on day"

            self.daily_title.setText(title)

            self.daily_chart.export_title = title

            self.daily_table.setModel(
                TableModel([], headers)
            )

            self.daily_chart.clear_chart()

            # ⭐ quan trọng: reset figure state an toàn
            self.daily_chart.figure.canvas.draw_idle()

            return

        # ===== CASE CÓ NGÀY =====
        title = f"Yield ARTs machine on day | Date: {date}"

        self.daily_title.setText(title)

        self.daily_chart.export_title = title

        data = self.db.get_daily_eqp_summary(date)

        self.daily_table.setModel(
            TableModel(data, headers)
        )

        self.daily_table.resizeColumnsToContents()

        # ⭐ QUAN TRỌNG: render xong mới export ổn định
        self.daily_chart.plot_data(data)

        # 🔥 bắt buộc flush canvas để tránh crash khi savefig
        self.daily_chart.figure.canvas.draw()

        self.daily_table.setFixedHeight(450)

        self.daily_chart.setMinimumHeight(450)
        self.daily_chart.setMaximumHeight(450)

    ###Load BIEU DO MA LOI MAY DUOC CHON
    def get_selected_scrap_codes(self):

        result = []

        for i in range(
                self.scrap_filter.count()
        ):

            item = self.scrap_filter.item(i)

            if item.checkState():
                result.append(
                    item.text()
                )

        return result

    def load_ppm_monitor_chart(self):

        eqp = self.cmb_eqp.currentText()
        if eqp in ["", "All", "Chọn EQP"]:
            self.ppm_monitor_title.setText("Yield ARTs By EQP")
            self.ppm_monitor_chart.clear_chart()
            return

        title = f"Yield ARTs By EQP | EQP: {eqp}"

        self.ppm_monitor_title.setText(title)

        # 🔥 gắn metadata export giống analyze
        self.ppm_monitor_chart.export_title = title
        date_from, date_to = (
            self.get_date_range()
        )

        summary_data = (
            self.db.get_summary_data(
                eqp,
                date_from,
                date_to
            )
        )

        ppm_data = self.db.get_ppm_summary_data(
            summary_data
        )

        self.current_ppm_data = ppm_data

        self.ppm_monitor_chart.plot_data(
            ppm_data,
            self.get_selected_scrap_codes(),
            self.db.get_scrap_codes()
        )

    def load_handler_monitor_chart(self):

        eqp = self.cmb_eqp.currentText()

        selected_codes = self.get_selected_scrap_codes()
        all_codes = self.db.get_scrap_codes()
        date_from, date_to = self.get_date_range()

        for group in self.handler_monitor_groups:

            try:
                handler_no = group["handler"]

                title = f"Yield ARTs By Handler {handler_no} | EQP: {eqp}"

                group["title"].setText(title)

                chart = group["chart"]

                # 🔥 gắn metadata export (QUAN TRỌNG CHO EXCEL)
                chart.export_title = title

                summary_data = self.db.get_handler_summary_data(
                    eqp,
                    handler_no,
                    date_from,
                    date_to
                )

                ppm_data = self.db.get_ppm_summary_data(summary_data)

                # =========================
                # 🔥 SAFE CHECK (TRÁNH CRASH)
                # =========================
                if not ppm_data or len(ppm_data) == 0:
                    chart.clear_chart()
                    continue

                # =========================
                # 🔥 PLOT
                # =========================
                chart.plot_data(
                    ppm_data,
                    selected_codes,
                    all_codes
                )

                # =========================
                # 🔥 STABILIZE (TRÁNH EXPORT LỖI)
                # =========================
                chart.figure.canvas.draw_idle()

            except Exception as e:
                print(f"Handler {group.get('handler')} ERROR:", e)
                continue

    ##HIEN THI TABLE SLOT THEO THANG
    def load_slot_yield_table(self):

        try:

            eqp = self.cmb_eqp.currentText()

            handler = self.cmb_handler.currentText()

            zone = self.cmb_zone.currentText()

            self.slot_yield_title.setText(
                f"Yield Slot On Month | EQP: {eqp} & Handler: {handler} & Zone: {zone}"
            )

            date_from, date_to = self.get_date_range()

            headers = self.db.get_slot_headers()

            data = self.db.get_slot_table_data(
                eqp=eqp,
                handler=handler,
                zone=zone,
                date_from=date_from,
                date_to=date_to
            )

            self.slot_yield_table.setModel(
                TableModel(
                    data,
                    headers
                )
            )

            self.slot_yield_table.resizeColumnsToContents()

            self.slot_yield_table.resizeRowsToContents()

            self.slot_yield_table.setFixedHeight(
                160
            )

        except Exception as e:

            import traceback

            traceback.print_exc()

            print(
                "LOAD SLOT ERROR:",
                repr(e)
            )

    ##HIEN THI TABLE TUNG SLOT THEO NGAY DUOC CHON
    def load_slot_daily_table(self):

        try:

            eqp = self.cmb_eqp.currentText()

            handler = self.cmb_handler.currentText()

            zone = self.cmb_zone.currentText()

            file_date = self.cmb_date.currentText()
            headers = self.db.get_slot_headers()
            if (
                    file_date in ["", "Chọn ngày"]
                    or eqp in ["", "Chọn EQP"]
                    or handler in ["", "Chọn Handler"]
                    or zone in ["", "Chọn Zone"]
            ):

                self.slot_daily_table.setModel(
                    TableModel([], headers)
                )

                return

            self.slot_daily_title.setText(
                f"Yield Slot On Day | EQP: {eqp} & Handler: {handler} & Zone: {zone} & Date: {file_date}"
            )

            headers = self.db.get_slot_headers()

            data = self.db.get_slot_table_data(
                eqp=eqp,
                handler=handler,
                zone=zone,
                file_date=file_date
            )

            self.slot_daily_table.setModel(
                TableModel(
                    data,
                    headers
                )
            )

            self.slot_daily_table.resizeColumnsToContents()

            self.slot_daily_table.resizeRowsToContents()

            self.slot_daily_table.setFixedHeight(
                160
            )

        except Exception as e:

            import traceback

            traceback.print_exc()

            print(
                "LOAD SLOT DAILY ERROR:",
                repr(e)
            )

    ###BIEU DO TUNG SLOT TRONG CA THANG
    def load_slot_yield_chart(self):

        try:

            eqp = self.cmb_eqp.currentText()
            handler = self.cmb_handler.currentText()
            zone = self.cmb_zone.currentText()

            date_from, date_to = self.get_date_range()

            # TITLE (UI + EXPORT)
            title = (
                f"Yield Slot On Month | EQP: {eqp} & Handler: {handler} & Zone: {zone}"
            )

            self.slot_yield_chart_title.setText(title)

            # gắn cho Excel export
            self.slot_yield_chart.export_title = title

            slots, fails, yields = (
                self.db.get_slot_chart_data(
                    eqp=eqp,
                    handler=handler,
                    zone=zone,
                    date_from=date_from,
                    date_to=date_to
                )
            )

            self.slot_yield_chart.update_chart(
                slots,
                fails,
                yields,
                eqp,
                handler,
                zone
            )

        except Exception as e:

            import traceback
            traceback.print_exc()

            print(
                "LOAD SLOT CHART ERROR:",
                repr(e)
            )

    ####BIEU DO TUNG SLOT THEO  NGAY DUOC CHON
    def load_slot_daily_chart(self):
        try:

            eqp = self.cmb_eqp.currentText()

            handler = self.cmb_handler.currentText()

            zone = self.cmb_zone.currentText()

            file_date = self.cmb_date.currentText()

            if (
                    not eqp
                    or not handler
                    or not zone
                    or not file_date
            ):
                return

            title = (
                f"Yield Slot On Day | EQP: {eqp} & Handler: {handler} & Zone: {zone} & Date: {file_date}"
            )

            self.slot_daily_chart_title.setText(title)

            # gắn cho Excel export
            self.slot_daily_chart.export_title = title

            slots, fails, yields = (
                self.db.get_slot_chart_data(
                    eqp=eqp,
                    handler=handler,
                    zone=zone,
                    file_date=file_date
                )
            )

            self.slot_daily_chart.update_chart(
                slots,
                fails,
                yields,
                eqp,
                handler,
                zone
            )

        except Exception as e:

            import traceback

            traceback.print_exc()

            print(
                "LOAD SLOT DAILY CHART ERROR:",
                repr(e)
            )


    ####TABLE 1 SLOT TUNG NGAY TRONG THANG
    def load_slot_daily_analysis_table(self):

        try:

            eqp = self.cmb_eqp.currentText()

            handler = self.cmb_handler.currentText()

            zone = self.cmb_zone.currentText()

            slot = self.cmb_slot.currentText()

            date_from, date_to = (
                self.get_date_range()
            )

            if (
                    not eqp
                    or not handler
                    or not zone
                    or not slot
            ):
                return

            headers = (
                self.db.get_slot_daily_headers()
            )

            data, total_fail, total_yield = (
                self.db.get_slot_daily_summary(
                    eqp,
                    handler,
                    zone,
                    slot,
                    date_from,
                    date_to
                )
            )
            self.slot_daily_analyze.setText(
                f"Yield Slot On Day | EQP: {eqp} & Handler: {handler} & Zone: {zone} & Slot: {slot}"
            )

            self.slot_daily_total_label.setText(
                f"Total Fail : {total_fail}  |  Yield : {total_yield:.2f}%"
            )

            self.slot_daily_analysis_table.setModel(
                TableModel(
                    data,
                    headers,
                    highlight_errors=True
                )
            )

            self.slot_daily_analysis_table.resizeColumnsToContents()

            self.slot_daily_analysis_table.resizeRowsToContents()

        except Exception as e:

            import traceback

            traceback.print_exc()

            print(
                "LOAD SLOT DAILY ANALYSIS ERROR:",
                repr(e)
            )
    ##BIEU DO 1 SLOT TUNG NGAY TRONG THANG
    def load_yield_slot_chart(self):

        eqp = self.cmb_eqp.currentText()

        handler = self.cmb_handler.currentText()

        zone = self.cmb_zone.currentText()

        slot = self.cmb_slot.currentText()
        if (
                not eqp
                or not handler
                or not zone
                or not slot
        ):
            return

        title = (
            f"Yield Slot On Day | EQP: {eqp} & Handler: {handler} & Zone: {zone} & Slot: {slot}"
        )
        self.yield_slot_chart_title.setText(title)

        # gắn cho Excel export
        self.yield_slot_chart.export_title = title

        date_from, date_to = self.get_date_range()

        selected_scraps = (
            self.get_selected_scrap_codes()
        )

        dates, yields, scrap_series = (
            self.db.get_slot_daily_chart_data(
                eqp,
                handler,
                zone,
                slot,
                date_from,
                date_to,
                selected_scraps
            )
        )
        self.yield_slot_chart.update_chart(
            dates,
            yields,
            scrap_series,
            eqp,
            handler,
            zone,
            slot
        )

    ####TONG HOP MA LOI TAT CA CAC MAY TUNG NGAY TRONG THANG
    def load_yield_fail_daily_table(self):

        try:

            date_from, date_to = (
                self.get_date_range()
            )

            headers = (
                self.db.get_yield_fail_daily_headers()
            )

            data, total_fail, total_yield = (
                self.db.get_yield_fail_daily_data(
                    date_from,
                    date_to
                )
            )

            self.yield_fail_daily_title.setText(
                f"Yield Fail Qty Daily | {date_from} - {date_to}"
            )


            self.yield_fail_daily_table.setModel(
                TableModel(
                    data,
                    headers,
                    highlight_errors=True
                )
            )

            self.yield_fail_daily_table.resizeColumnsToContents()

            self.yield_fail_daily_table.resizeRowsToContents()

        except Exception as e:

            import traceback

            traceback.print_exc()

            print(
                "LOAD YIELD FAIL DAILY ERROR:",
                repr(e)
            )

    ###BIEU DO MA LOI TAT CA CAC MAY TRONG THANG
    def load_yield_fail_daily_chart(self):

        try:

            date_from, date_to = (
                self.get_date_range()
            )

            selected_scraps = (
                self.get_selected_scrap_codes()
            )

            (
                dates,
                yields,
                scrap_series
            ) = self.db.get_yield_fail_daily_chart_data(
                date_from=date_from,
                date_to=date_to,
                selected_scraps=selected_scraps
            )

            title = (
                f"Yield Fail Qty Daily Chart | {date_from} - {date_to}"
            )
            self.yield_fail_daily_chart_title.setText(title)

            # gắn cho Excel export
            self.yield_fail_daily_chart.export_title = title

            self.yield_fail_daily_chart.update_chart(
                dates,
                yields,
                scrap_series
            )

        except Exception as e:

            import traceback

            traceback.print_exc()

            print(
                "LOAD YIELD FAIL DAILY CHART ERROR:",
                repr(e)
            )

    ####THONG KE TUNG MA SAN PHAM TREN TUNG EQP
    def load_model_daily_table(self):

        try:

            model = self.cmb_model.currentText()

            eqp = self.cmb_eqp.currentText()

            handler = self.cmb_handler.currentText()

            zone = self.cmb_zone.currentText()

            slot = self.cmb_slot.currentText()

            date_from, date_to = (
                self.get_date_range()
            )

            if not model:
                return

            headers = (
                self.db.get_model_daily_headers()
            )

            data, total_fail, total_yield = (
                self.db.get_model_daily_summary(
                    model=model,
                    date_from=date_from,
                    date_to=date_to,
                    eqp=eqp,
                    handler=handler,
                    zone=zone,
                    slot=slot
                )
            )

            self.model_daily_title.setText(
                f"Model Daily Summary | Model: {model} & Time: {date_from} - {date_to} & EQP: {eqp} & Handler: {handler} & Zone: {zone} | Slot : {slot}"
            )

            self.model_daily_table.setModel(
                TableModel(
                    data,
                    headers,
                    highlight_errors=True
                )
            )

            self.model_daily_table.resizeColumnsToContents()

            self.model_daily_table.resizeRowsToContents()

        except Exception as e:

            import traceback

            traceback.print_exc()

            print(
                "LOAD MODEL DAILY ERROR:",
                repr(e)
            )

    ####BIEU DO THONG KE TUNG MODEL TREN TUNG EQP
    def load_model_daily_chart(self):

        try:

            model = self.cmb_model.currentText()

            eqp = self.cmb_eqp.currentText()

            handler = self.cmb_handler.currentText()

            zone = self.cmb_zone.currentText()

            slot = self.cmb_slot.currentText()

            date_from, date_to = (
                self.get_date_range()
            )
            # self.model_daily_chart_title.setText(
            #     f"Model Daily Summary | Model: {model} & Time: {date_from} - {date_to} & EQP: {eqp} & Handler: {handler} & Zone: {zone} | Slot : {slot}"
            # )
            title = (
                f"Model Daily Summary | Model: {model} & Time: {date_from} - {date_to} & EQP: {eqp} & Handler: {handler} & Zone: {zone} | Slot : {slot}"
            )
            self.model_daily_chart_title.setText(title)

            # gắn cho Excel export
            self.model_daily_chart.export_title = title

            selected_scraps = (
                self.get_selected_scrap_codes()
            )

            dates, yields, scrap_series = (
                self.db.get_model_daily_chart_data(
                    model=model,
                    date_from=date_from,
                    date_to=date_to,
                    eqp=eqp,
                    handler=handler,
                    zone=zone,
                    slot=slot,
                    selected_scraps=selected_scraps
                )
            )

            self.model_daily_chart.update_chart(
                dates,
                yields,
                scrap_series
            )

        except Exception as e:

            import traceback

            traceback.print_exc()

            print(
                "LOAD MODEL DAILY CHART ERROR:",
                repr(e)
            )


    #####================QUẢN LÝ DATABASE
    def create_database_page(self):

        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        self.create_database_filter(layout)

        content_layout = QHBoxLayout()
        content_layout.setSpacing(12)
        content_layout.setAlignment(Qt.AlignTop)

        self.create_database_table(content_layout)
        self.create_auto_import_panel(content_layout)

        content_layout.addStretch()

        layout.addLayout(content_layout)

        self.database_page.setLayout(layout)

        self.load_database_table()
        self.load_auto_import_config()

    def create_database_filter(
            self,
            parent_layout
    ):

        top_layout = QHBoxLayout()
        top_layout.setSpacing(8)

        # self.txt_search_date = QLineEdit()
        # self.txt_search_date.setFixedHeight(32)
        # self.txt_search_date.setFixedWidth(290)
        # self.txt_search_date.setPlaceholderText(
        #     "Search File Date...20260701"
        # )
        self.btn_filter_month = QPushButton(
            "File Month ▼"
        )
        self.btn_filter_date = QPushButton(
            "File Date ▼"
        )

        self.btn_filter_date.setFixedHeight(32)
        self.btn_filter_date.setFixedWidth(150)

        self.btn_filter_date.setStyleSheet("""
            QPushButton {
                background-color: white;
                color: #202020;
                border: 1px solid #A0A0A0;
                border-radius: 4px;
                padding: 5px 10px;
                text-align: left;
            }

            QPushButton:hover {
                border: 1px solid #0078D7;
                background-color: #F4F9FF;
            }
        """)

        self.btn_filter_month.setFixedHeight(32)
        self.btn_filter_month.setFixedWidth(140)

        self.btn_filter_month.setStyleSheet("""
            QPushButton {
                background-color: white;
                color: #202020;
                border: 1px solid #A0A0A0;
                border-radius: 4px;
                padding: 5px 10px;
                text-align: left;
            }

            QPushButton:hover {
                border: 1px solid #0078D7;
                background-color: #F4F9FF;
            }
        """)

        self.chk_select_all_visible = QCheckBox(
            "Select All"
        )

        self.chk_select_all_visible.setTristate(
            False
        )

        self.chk_select_all_visible.setStyleSheet("""
            QCheckBox {
                font-family: "Segoe UI";
                font-size: 11px;
                font-weight: bold;
            }
        """)

        button_style = """
            QPushButton {
                background-color: #0078D7;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 5px;
            }

            QPushButton:hover {
                background-color: #1E90FF;
            }
        """

        # self.btn_search_date = QPushButton(
        #     "Search"
        # )
        # self.btn_search_date.setFixedHeight(32)
        # self.btn_search_date.setFixedWidth(120)
        # self.btn_search_date.setStyleSheet(
        #     button_style
        # )

        self.btn_refresh_date = QPushButton(
            "Refresh"
        )
        self.btn_refresh_date.setFixedHeight(32)
        self.btn_refresh_date.setFixedWidth(120)
        self.btn_refresh_date.setStyleSheet(
            button_style
        )

        self.btn_delete_date = QPushButton(
            "Delete Selected"
        )
        self.btn_delete_date.setFixedHeight(32)
        self.btn_delete_date.setFixedWidth(120)
        self.btn_delete_date.setStyleSheet(
            button_style
        )
        ##them export excel
        self.btn_export_excel = QPushButton(
            "Export Excel"
        )
        self.btn_export_excel.setFixedHeight(32)
        self.btn_export_excel.setFixedWidth(120)
        self.btn_export_excel.setStyleSheet(
            button_style
        )
        ####3
        top_layout.addWidget(
            self.chk_select_all_visible
        )
        top_layout.addWidget(
            self.btn_filter_month
        )
        top_layout.addWidget(
            self.btn_filter_date
        )
        # top_layout.addWidget(
        #     self.txt_search_date
        # )
        #
        # top_layout.addWidget(
        #     self.btn_search_date
        # )

        top_layout.addWidget(
            self.btn_refresh_date
        )

        top_layout.addWidget(
            self.btn_delete_date
        )
        ##them export excel
        top_layout.addWidget(
            self.btn_export_excel
        )

        top_layout.addStretch()

        parent_layout.addLayout(
            top_layout
        )

        # self.btn_search_date.clicked.connect(
        #     self.search_database_date
        # )

        self.btn_refresh_date.clicked.connect(
            self.load_database_table
        )

        self.btn_delete_date.clicked.connect(
            self.delete_selected_dates
        )
        self.btn_export_excel.clicked.connect(
            self.export_selected_dates_to_excel
        )
        self.btn_filter_month.clicked.connect(
            self.show_month_filter_popup
        )

        self.chk_select_all_visible.clicked.connect(
            self.select_all_visible_rows
        )
        self.btn_filter_date.clicked.connect(
            self.show_date_filter_popup
        )

    def create_auto_import_panel(self, parent_layout):

        # Widget ngoài để chứa tiêu đề và group box
        panel_widget = QWidget()
        # panel_widget.setMinimumWidth(600)
        # panel_widget.setMaximumWidth(650)
        panel_widget.setMinimumWidth(420)
        panel_widget.setMaximumWidth(480)

        panel_layout = QVBoxLayout(panel_widget)
        panel_layout.setContentsMargins(0, 0, 0, 0)
        panel_layout.setSpacing(5)

        # Tiêu đề riêng để bảo đảm chữ in đậm
        self.lbl_auto_import_title = QLabel("AUTO IMPORT LOG")
        self.lbl_auto_import_title.setStyleSheet("""
            QLabel {
                font-family: "Segoe UI";
                font-size: 13px;
                font-weight: bold;
                color: #202020;
                padding-left: 4px;
                padding-bottom: 2px;
            }
        """)

        panel_layout.addWidget(
            self.lbl_auto_import_title,
            alignment=Qt.AlignLeft
        )

        # Group box chỉ dùng để vẽ khung
        self.auto_import_group = QGroupBox()
        self.auto_import_group.setStyleSheet("""
            QGroupBox {
                border: 1px solid #666666;
                border-radius: 5px;
                background-color: #ffffff;
            }
        """)

        group_layout = QVBoxLayout(self.auto_import_group)
        group_layout.setContentsMargins(14, 14, 14, 14)
        group_layout.setSpacing(9)

        # Enable Auto Import
        self.chk_enable_auto_import = QCheckBox(
            "Enable Auto Import Log"
        )

        self.chk_enable_auto_import.setStyleSheet("""
            QCheckBox {
                font-family: "Segoe UI";
                font-size: 12px;
                font-weight: bold;
            }
        """)

        group_layout.addWidget(
            self.chk_enable_auto_import
        )

        # Import Time label
        time_label = QLabel("Import Time")
        time_label.setStyleSheet("""
            QLabel {
                font-family: "Segoe UI";
                font-size: 12px;
                font-weight: bold;
                color: #202020;
            }
        """)

        group_layout.addWidget(time_label)

        # Import Time input
        self.time_auto_import = QTimeEdit()
        self.time_auto_import.setDisplayFormat("HH:mm")
        self.time_auto_import.setTime(QTime(8, 0))
        self.time_auto_import.setFixedWidth(120)
        self.time_auto_import.setFixedHeight(26)

        self.time_auto_import.setStyleSheet("""
            QTimeEdit {
                border: 1px solid #8a8a8a;
                border-radius: 2px;
                padding-left: 4px;
                background-color: white;
            }

            QTimeEdit:focus {
                border: 1px solid #0078d7;
            }
        """)

        group_layout.addWidget(
            self.time_auto_import,
            alignment=Qt.AlignLeft
        )

        # Log Folder label
        folder_label = QLabel(
            "Log Folder "
            "(Chọn đường dẫn tới folder chứa log của tất cả các thiết bị)"
        )

        folder_label.setWordWrap(True)

        folder_label.setStyleSheet("""
            QLabel {
                font-family: "Segoe UI";
                font-size: 12px;
                font-weight: bold;
                color: #202020;
            }
        """)

        group_layout.addWidget(folder_label)

        # Folder row
        folder_row = QHBoxLayout()
        folder_row.setContentsMargins(0, 0, 0, 0)
        folder_row.setSpacing(8)

        self.txt_auto_import_folder = QLineEdit()
        self.txt_auto_import_folder.setReadOnly(True)
        self.txt_auto_import_folder.setPlaceholderText(
            "Chưa chọn folder log"
        )
        self.txt_auto_import_folder.setMinimumWidth(240)
        self.txt_auto_import_folder.setFixedHeight(28)

        self.txt_auto_import_folder.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Fixed
        )

        self.txt_auto_import_folder.setStyleSheet("""
            QLineEdit {
                border: 1px solid #8a8a8a;
                border-radius: 2px;
                padding-left: 5px;
                background-color: white;
            }

            QLineEdit:focus {
                border: 1px solid #0078d7;
            }
        """)

        self.btn_select_auto_import_folder = QPushButton(
            "Select Folder"
        )
        self.btn_select_auto_import_folder.setStyleSheet("""
                                    QPushButton {
                                        background-color: #0078D7;
                                        color: white;
                                        border: none;
                                        border-radius: 5px;
                                        padding: 5px;
                                    }
                                    QPushButton:hover {
                                        background-color: #1E90FF;
                                    }
                                """)
        self.btn_select_auto_import_folder.setFixedWidth(110)
        self.btn_select_auto_import_folder.setFixedHeight(30)

        folder_row.addWidget(
            self.txt_auto_import_folder,
            stretch=1
        )

        folder_row.addWidget(
            self.btn_select_auto_import_folder
        )

        group_layout.addLayout(folder_row)

        # Save button
        self.btn_save_auto_import = QPushButton(
            "Save Configuration"
        )
        self.btn_save_auto_import.setStyleSheet("""
                                            QPushButton {
                                                background-color: #0078D7;
                                                color: white;
                                                border: none;
                                                border-radius: 5px;
                                                padding: 5px;
                                            }
                                            QPushButton:hover {
                                                background-color: #1E90FF;
                                            }
                                        """)
        self.btn_save_auto_import.setFixedWidth(160)
        self.btn_save_auto_import.setFixedHeight(32)

        group_layout.addWidget(
            self.btn_save_auto_import,
            alignment=Qt.AlignLeft
        )

        # Không thêm addStretch tại đây
        panel_layout.addWidget(self.auto_import_group)

        # Kết nối sự kiện
        self.btn_select_auto_import_folder.clicked.connect(
            self.select_auto_import_folder
        )

        self.btn_save_auto_import.clicked.connect(
            self.save_auto_import_config
        )

        # Thêm panel vào layout bên phải
        parent_layout.addWidget(
            panel_widget,
            0,
            Qt.AlignTop
        )

    def select_auto_import_folder(self):
        folder = QFileDialog.getExistingDirectory(
            self,
            "Select Log Folder",
            self.txt_auto_import_folder.text().strip()
        )

        if folder:
            self.txt_auto_import_folder.setText(folder)

    def load_auto_import_config(self):
        config = self.auto_import_service.get_config()

        if not config:
            return

        enable, import_time, log_folder, _ = config

        self.chk_enable_auto_import.setChecked(
            bool(enable)
        )

        self.txt_auto_import_folder.setText(
            log_folder or ""
        )

        try:
            hour, minute = map(
                int,
                (import_time or "00:00").split(":")
            )

            self.time_auto_import.setTime(
                QTime(hour, minute)
            )

        except (TypeError, ValueError):
            self.time_auto_import.setTime(
                QTime(0, 0)
            )

    def save_auto_import_config(self):
        enable = (
            1
            if self.chk_enable_auto_import.isChecked()
            else 0
        )

        import_time = (
            self.time_auto_import
            .time()
            .toString("HH:mm")
        )

        log_folder = (
            self.txt_auto_import_folder
            .text()
            .strip()
        )

        if enable and not log_folder:
            QMessageBox.warning(
                self,
                "Auto Import",
                "Vui lòng chọn folder chứa file log."
            )
            return

        self.auto_import_service.save_config(
            enable,
            import_time,
            log_folder
        )

        QMessageBox.information(
            self,
            "Auto Import",
            "Auto Import Log Saved"
        )

    # def create_database_table(
    #         self,
    #         parent_layout
    # ):
    #
    #     self.database_table = QTableWidget()
    #     self.database_table.setFixedWidth(800)
    #     self.database_table.setColumnCount(5)
    #
    #     self.database_table.setHorizontalHeaderLabels([
    #         "",
    #         "File Date",
    #         "Load Time",
    #         "Total Lot ID",
    #         "Total Qty"
    #     ])
    #
    #     self.database_table.horizontalHeader().setStretchLastSection(
    #         True
    #     )
    #
    #     parent_layout.addWidget(
    #         self.database_table
    #     )
    def create_database_table(
            self,
            parent_layout
    ):

        self.database_table = QTableView()

        self.database_table.setMinimumWidth(850)
        self.database_table.setMaximumWidth(950)

        self.database_table.setAlternatingRowColors(
            True
        )

        self.database_table.setSelectionBehavior(
            QTableView.SelectRows
        )

        self.database_table.setSelectionMode(
            QTableView.SingleSelection
        )

        # Không bật sorting trước khi gắn model.
        self.database_model = QStandardItemModel(
            self
        )

        self.database_model.setColumnCount(6)

        self.database_model.setHorizontalHeaderLabels([
            "",
            "File Month",
            "File Date",
            "Load Time",
            "Total Lot ID",
            "Total Qty"
        ])

        self.database_proxy_model = (
            DatabaseFilterProxyModel(self)
        )

        self.database_proxy_model.setSourceModel(
            self.database_model
        )

        self.database_table.setModel(
            self.database_proxy_model
        )

        # Chỉ bật sorting sau khi đã gắn model.
        self.database_table.setSortingEnabled(
            True
        )

        header = (
            self.database_table
            .horizontalHeader()
        )

        header.setSectionResizeMode(
            0,
            QHeaderView.Fixed
        )

        header.setSectionResizeMode(
            1,
            QHeaderView.Fixed
        )

        header.setSectionResizeMode(
            2,
            QHeaderView.Fixed
        )

        header.setSectionResizeMode(
            3,
            QHeaderView.Stretch
        )

        header.setSectionResizeMode(
            4,
            QHeaderView.Fixed
        )

        header.setSectionResizeMode(
            5,
            QHeaderView.Fixed
        )

        self.database_table.setColumnWidth(
            0,
            48
        )

        self.database_table.setColumnWidth(
            1,
            110
        )

        self.database_table.setColumnWidth(
            2,
            110
        )

        self.database_table.setColumnWidth(
            4,
            120
        )

        self.database_table.setColumnWidth(
            5,
            120
        )

        self.database_available_months = []
        self.database_selected_months = set()
        self.database_available_dates = []
        self.database_selected_dates = set()
        self.database_model.itemChanged.connect(
            self.database_checkbox_changed
        )

        parent_layout.addWidget(
            self.database_table
        )
    # def load_database_table(self):
    #
    #     df = self.db.get_date_summary()
    #
    #     self.populate_database_table(df)
    # def load_database_table(self):
    #
    #     try:
    #         df = self.db.get_date_summary()
    #
    #         print(
    #             "DATABASE SUMMARY ROWS:",
    #             len(df)
    #         )
    #
    #         print(
    #             "DATABASE SUMMARY COLUMNS:",
    #             df.columns.tolist()
    #         )
    #
    #         self.populate_database_table(
    #             df
    #         )
    #
    #     except Exception as error:
    #
    #         QMessageBox.critical(
    #             self,
    #             "Database Table Error",
    #             (
    #                 "Không thể tải danh sách ngày.\n\n"
    #                 f"Error: {error}"
    #             )
    #         )
    def load_database_table(self):

        df = self.db.get_date_summary()

        self.populate_database_table(
            df
        )

    # def populate_database_table(
    #         self,
    #         df
    # ):
    #
    #     self.database_table.setRowCount(
    #         len(df)
    #     )
    #
    #     for row, (_, data) in enumerate(
    #             df.iterrows()
    #     ):
    #         checkbox = QTableWidgetItem()
    #
    #         checkbox.setFlags(
    #             Qt.ItemIsUserCheckable |
    #             Qt.ItemIsEnabled
    #         )
    #
    #         checkbox.setCheckState(
    #             Qt.Unchecked
    #         )
    #
    #         self.database_table.setItem(
    #             row,
    #             0,
    #             checkbox
    #         )
    #
    #         self.database_table.setItem(
    #             row,
    #             1,
    #             QTableWidgetItem(
    #                 str(data["File_Date"])
    #             )
    #         )
    #         load_time = data["Created_At"]
    #
    #         if pd.isna(load_time):
    #             load_time = "N/A"
    #
    #         self.database_table.setItem(
    #             row,
    #             2,
    #             QTableWidgetItem(
    #                 str(load_time)
    #             )
    #         )
    #
    #         self.database_table.setItem(
    #             row,
    #             3,
    #             QTableWidgetItem(
    #                 f"{int(data['Total_Lots']):,}"
    #             )
    #         )
    #
    #         self.database_table.setItem(
    #             row,
    #             4,
    #             QTableWidgetItem(
    #                 f"{int(data['Total_Qty']):,}"
    #             )
    #         )
    def populate_database_table(
            self,
            df
    ):

        self.database_model.blockSignals(True)

        try:
            # Xóa dữ liệu cũ nhưng giữ nguyên tiêu đề.
            self.database_model.removeRows(
                0,
                self.database_model.rowCount()
            )

            # Xóa tất cả filter trước khi nạp dữ liệu mới.
            self.database_proxy_model.clear_all_filters()

            self.database_available_months = []
            self.database_selected_months = set()

            self.database_available_dates = []
            self.database_selected_dates = set()

            if df is None or df.empty:
                self.update_month_filter_button_text()

                self.update_select_all_visible_state()

                return

            required_columns = {
                "File_Date",
                "Created_At",
                "Total_Lots",
                "Total_Qty"
            }

            missing_columns = (
                    required_columns -
                    set(df.columns)
            )

            if missing_columns:
                raise ValueError(
                    "Thiếu cột trong dữ liệu: "
                    + ", ".join(
                        sorted(missing_columns)
                    )
                )

            for _, data in df.iterrows():

                file_date = str(
                    data["File_Date"]
                ).strip()

                if not file_date:
                    continue

                # File Month được tạo trực tiếp từ File Date.
                file_month = file_date[:6]

                load_time = data["Created_At"]

                if pd.isna(load_time):
                    load_time = "N/A"
                else:
                    load_time = str(load_time)

                total_lots = data["Total_Lots"]
                total_qty = data["Total_Qty"]

                if pd.isna(total_lots):
                    total_lots = 0

                if pd.isna(total_qty):
                    total_qty = 0

                total_lots = int(total_lots)
                total_qty = int(total_qty)

                checkbox_item = QStandardItem()

                checkbox_item.setCheckable(True)
                checkbox_item.setEditable(False)
                checkbox_item.setCheckState(
                    Qt.Unchecked
                )

                month_item = QStandardItem(
                    file_month
                )

                month_item.setEditable(False)

                date_item = QStandardItem(
                    file_date
                )

                date_item.setEditable(False)

                load_time_item = QStandardItem(
                    load_time
                )

                load_time_item.setEditable(False)

                total_lots_item = QStandardItem(
                    f"{total_lots:,}"
                )

                total_lots_item.setEditable(False)

                total_lots_item.setData(
                    total_lots,
                    Qt.UserRole
                )

                total_qty_item = QStandardItem(
                    f"{total_qty:,}"
                )

                total_qty_item.setEditable(False)

                total_qty_item.setData(
                    total_qty,
                    Qt.UserRole
                )

                self.database_model.appendRow([
                    checkbox_item,
                    month_item,
                    date_item,
                    load_time_item,
                    total_lots_item,
                    total_qty_item
                ])

                self.database_available_months.append(
                    file_month
                )
                self.database_available_dates.append(
                    file_date
                )

            self.database_available_months = sorted(
                set(self.database_available_months),
                reverse=True
            )

            # Ban đầu coi tất cả tháng đều đang được chọn.
            self.database_selected_months = set(
                self.database_available_months
            )
            self.database_available_dates = sorted(
                set(self.database_available_dates),
                reverse=True
            )

            self.database_selected_dates = set(
                self.database_available_dates
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Populate Database Error",
                (
                    "Không thể hiển thị danh sách ngày.\n\n"
                    f"Error: {error}"
                )
            )

        finally:
            self.database_model.blockSignals(False)

        # Bắt Proxy cập nhật lại sau khi nạp model.
        self.database_proxy_model.invalidate()
        self.database_proxy_model.invalidateFilter()

        self.database_table.viewport().update()

        self.update_month_filter_button_text()
        self.update_date_filter_button_text()
        self.update_select_all_visible_state()

        print(
            "SOURCE MODEL ROWS:",
            self.database_model.rowCount()
        )

        print(
            "PROXY MODEL ROWS:",
            self.database_proxy_model.rowCount()
        )

    # def search_database_date(self):
    #
    #     date = (
    #         self.txt_search_date
    #         .text()
    #         .strip()
    #     )
    #
    #     if not date:
    #         self.load_database_table()
    #
    #         return
    #
    #     df = self.db.search_date_summary(
    #         date
    #     )
    #
    #     if df.empty:
    #         QMessageBox.information(
    #             self,
    #             "Info",
    #             "File Date not found."
    #         )
    #
    #         return
    #
    #     self.populate_database_table(
    #         df
    #     )
    # def search_database_date(self):
    #
    #     date = (
    #         self.txt_search_date
    #         .text()
    #         .strip()
    #     )
    #
    #     if not date:
    #
    #         self.load_database_table()
    #
    #         return
    #
    #     if (
    #             not date.isdigit() or
    #             len(date) != 8
    #     ):
    #
    #         QMessageBox.warning(
    #             self,
    #             "Invalid File Date",
    #             (
    #                 "File Date must contain "
    #                 "exactly 8 digits.\n\n"
    #                 "Example: 20260715"
    #             )
    #         )
    #
    #         return
    #
    #     df = self.db.search_date_summary(
    #         date
    #     )
    #
    #     if df.empty:
    #
    #         QMessageBox.information(
    #             self,
    #             "Info",
    #             "File Date not found."
    #         )
    #
    #         return
    #
    #     self.populate_database_table(
    #         df
    #     )

    # def get_selected_dates(self):
    #
    #     dates = []
    #
    #     for row in range(
    #             self.database_table.rowCount()
    #     ):
    #
    #         item = self.database_table.item(
    #             row,
    #             0
    #         )
    #
    #         if (
    #                 item and
    #                 item.checkState()
    #                 == Qt.Checked
    #         ):
    #             dates.append(
    #                 self.database_table.item(
    #                     row,
    #                     1
    #                 ).text()
    #             )
    #
    #     return dates
    def get_selected_dates(self):

        dates = []

        for source_row in range(
                self.database_model.rowCount()
        ):

            checkbox_item = (
                self.database_model.item(
                    source_row,
                    self.DATABASE_COL_CHECK
                )
            )

            if (
                    checkbox_item is not None and
                    checkbox_item.checkState()
                    == Qt.Checked
            ):

                date_item = (
                    self.database_model.item(
                        source_row,
                        self.DATABASE_COL_DATE
                    )
                )

                if date_item is not None:
                    dates.append(
                        date_item.text()
                    )

        return dates

    ##xuat log ra file excel
    def export_selected_dates_to_excel(self):

        dates = self.get_selected_dates()

        if not dates:
            QMessageBox.warning(
                self,
                "Warning",
                "Please select at least one File Date."
            )

            return

        try:

            df = self.db.get_data_by_dates(
                dates
            )

            if df.empty:
                QMessageBox.information(
                    self,
                    "Info",
                    "No data found for selected dates."
                )

                return

            if "ID" in df.columns:
                df = df.drop(
                    columns=["ID"]
                )

            sorted_dates = sorted(
                str(date)
                for date in dates
            )

            date_text = " & ".join(
                sorted_dates
            )

            default_file_name = (
                f"ARTs_Data.xlsx"
            )

            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Export Excel",
                default_file_name,
                "Excel Files (*.xlsx)"
            )

            if not file_path:
                return

            if not file_path.lower().endswith(
                    ".xlsx"
            ):
                file_path += ".xlsx"

            df.to_excel(
                file_path,
                index=False,
                sheet_name="Data",
                engine="openpyxl"
            )

            QMessageBox.information(
                self,
                "Success",
                (
                    "Export Excel completed.\n\n"
                    f"Selected dates: {len(dates)}\n"
                    f"Exported rows: {len(df):,}\n"
                    f"File:\n{file_path}"
                )
            )

        except PermissionError:

            QMessageBox.critical(
                self,
                "Export Error",
                (
                    "Cannot save the Excel file.\n\n"
                    "The file may already be open in Excel "
                    "or you do not have permission to write "
                    "to the selected folder."
                )
            )

        except ImportError:

            QMessageBox.critical(
                self,
                "Export Error",
                (
                    "The openpyxl library is not installed.\n\n"
                    "Please install it using:\n"
                    "python -m pip install openpyxl"
                )
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Export Error",
                (
                    "Export Excel failed.\n\n"
                    f"Error: {error}"
                )
            )

    def delete_selected_dates(self):

        dates = self.get_selected_dates()

        if not dates:
            QMessageBox.warning(
                self,
                "Warning",
                "Please select date."
            )

            return

        reply = QMessageBox.question(
            self,
            "Confirm Delete",
            (
                f"Delete all data "
                f"for {len(dates)} date(s)?"
            ),
            QMessageBox.Yes |
            QMessageBox.No
        )

        if reply != QMessageBox.Yes:
            return

        self.db.delete_dates(
            dates
        )

        QMessageBox.information(
            self,
            "Success",
            "Delete completed."
        )

        self.load_database_table()


    ####============THONG BAO SLOT LOI 3 LAN LIEN TIEP CA THANG VA NGAY DUOC CHON
    def create_alarm_page(self):

        layout = QVBoxLayout()

        self.alarm_table = QTableWidget()
        self.alarm_title = QLabel("List of slots fail 3 times in a row")
        self.alarm_title.setStyleSheet(
            """
            font-weight: bold;
            font-size: 14px;
            """
        )

        self.alarm_table.setColumnCount(11)

        self.alarm_table.setHorizontalHeaderLabels(
            [
                "DATE",
                "EQP",
                "HANDLER",
                "ZONE",
                "SLOT",
                "START DATETIME",
                "END DATETIME",
                "FAIL COUNT",
                "SCRAP CODE",
                "MODEL",
                "LOT ID"
            ]
        )
        layout.addWidget(
            self.alarm_title
        )
        layout.addWidget(
            self.alarm_table
        )
        ###double click de mo cua so moi
        self.alarm_table.cellDoubleClicked.connect(
            self.open_slot_fail_history
        )

        self.alarm_page.setLayout(
            layout
        )

    def load_alarm_data(self):


        selected_date = (
            self.cmb_date
            .currentText()
            .strip()
        )

        db = SQLiteService()

        if (
                selected_date
                and selected_date != "Chọn ngày"
        ):

            self.alarm_title.setText(
                f"List of slots fail 3 times in a row - {selected_date}"
            )

            try:

                df = db.get_alarm_summary(
                    selected_date,
                    selected_date
                )


                self.populate_alarm_table(df)

            except Exception as e:

                import traceback
                traceback.print_exc()

                print(e)

        else:

            date_from = (
                self.date_from
                .date()
                .toString("yyyyMMdd")
            )

            date_to = (
                self.date_to
                .date()
                .toString("yyyyMMdd")
            )

            self.alarm_title.setText(
                f"List of slots fail 3 times in a row ({date_from} - {date_to})"
            )

            try:

                df = db.get_alarm_summary(
                    date_from,
                    date_to
                )

                self.populate_alarm_table(df)

            except Exception as e:

                import traceback
                traceback.print_exc()

                print(e)

    def populate_alarm_table(
            self,
            df
    ):

        self.alarm_table.setRowCount(
            len(df)
        )

        for row_idx, row in enumerate(
                df.itertuples(index=False)
        ):
            self.alarm_table.setItem(
                row_idx,
                0,
                QTableWidgetItem(
                    str(row.DATE)
                )
            )

            self.alarm_table.setItem(
                row_idx,
                1,
                QTableWidgetItem(
                    str(row.EQP)
                )
            )

            self.alarm_table.setItem(
                row_idx,
                2,
                QTableWidgetItem(
                    str(row.HANDLER)
                )
            )

            self.alarm_table.setItem(
                row_idx,
                3,
                QTableWidgetItem(
                    str(row.ZONE)
                )
            )

            self.alarm_table.setItem(
                row_idx,
                4,
                QTableWidgetItem(
                    str(row.SLOT)
                )
            )

            self.alarm_table.setItem(
                row_idx,
                5,
                QTableWidgetItem(
                    str(row.START_TIME)
                )
            )

            self.alarm_table.setItem(
                row_idx,
                6,
                QTableWidgetItem(
                    str(row.END_TIME)
                )
            )

            self.alarm_table.setItem(
                row_idx,
                7,
                QTableWidgetItem(
                    str(row.COUNT_FAIL)
                )
            )
            self.alarm_table.setItem(
                row_idx,
                8,
                QTableWidgetItem(
                    str(row.SCRAP_CODE)
                )
            )
            self.alarm_table.setItem(
                row_idx,
                9,
                QTableWidgetItem(
                    str(row.MODEL_LIST)
                )
            )

            self.alarm_table.setItem(
                row_idx,
                10,
                QTableWidgetItem(
                    str(row.LOT_ID_LIST)
                )
            )

    ####============XU LY DOUBLE CLICK MO FAIL HISTORY
    def open_slot_fail_history(
            self,
            row,
            column
    ):

        eqp = self.alarm_table.item(
            row,
            1
        ).text()

        handler = self.alarm_table.item(
            row,
            2
        ).text()

        zone = self.alarm_table.item(
            row,
            3
        ).text()

        slot = self.alarm_table.item(
            row,
            4
        ).text()

        date_from = (
            self.date_from
            .date()
            .toString("yyyyMMdd")
        )

        date_to = (
            self.date_to
            .date()
            .toString("yyyyMMdd")
        )

        dialog = SlotFailHistoryDialog(
            eqp=eqp,
            handler=handler,
            zone=zone,
            slot=slot,
            date_from=date_from,
            date_to=date_to,
            parent=self
        )

        dialog.exec_()

    ####===========XUAT BIEU DO RA FILE EXCEL
    def export_excel(self):

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Excel File",
            "report.xlsx",
            "Excel Files (*.xlsx)"
        )

        if not file_path:
            return

        if not file_path.endswith(".xlsx"):
            file_path += ".xlsx"

        try:
            exporter = ExcelChartExporter(file_path)

            # add charts
            exporter.add_chart(self.chart)
            exporter.add_chart(self.daily_chart)
            exporter.add_chart(self.ppm_monitor_chart)

            # ADD HANDLER CHARTS

            monitor_dict = {
                group["handler"]: group
                for group in self.handler_monitor_groups
            }

            for handler_group in self.handler_groups:

                handler = handler_group["handler"]

                monitor_group = monitor_dict.get(handler)

                if monitor_group:
                    exporter.add_chart(monitor_group["chart"])

                exporter.add_chart(handler_group["monthly_chart"])
                exporter.add_chart(handler_group["daily_chart"])

            exporter.add_chart(self.slot_yield_chart)
            exporter.add_chart(self.slot_daily_chart)
            exporter.add_chart(self.yield_slot_chart)
            exporter.add_chart(self.yield_fail_daily_chart)
            exporter.add_chart(self.model_daily_chart)

            exporter.save()

            QMessageBox.information(
                self,
                "Export Success",
                f"File saved successfully:\n{file_path}"
            )

        except Exception as e:


            QMessageBox.critical(
                self,
                "Export Failed",
                f"Error while exporting:\n{str(e)}"
            )

    def show_month_filter_popup(self):

        if not self.database_available_months:
            QMessageBox.information(
                self,
                "File Month",
                "Không có dữ liệu tháng để lọc."
            )

            return

        popup = ExcelFilterPopup(
            title="Filter File Month",
            parent=self
        )

        popup.set_values(
            self.database_available_months,
            self.database_selected_months
        )

        popup.filter_applied.connect(
            self.apply_month_filter
        )

        popup.exec_()


    # def apply_month_filter(
    #         self,
    #         selected_months
    # ):
    #
    #     self.database_selected_months = set(
    #         selected_months
    #     )
    #
    #     all_months = set(
    #         self.database_available_months
    #     )
    #
    #     if (
    #             not selected_months or
    #             set(selected_months) == all_months
    #     ):
    #         self.database_proxy_model.clear_column_filter(
    #             self.DATABASE_COL_MONTH
    #         )
    #
    #     else:
    #         self.database_proxy_model.set_column_filter(
    #             self.DATABASE_COL_MONTH,
    #             selected_months
    #         )
    #
    #     self.update_month_filter_button_text()
    #
    #     self.update_select_all_visible_state()
    def apply_month_filter(
            self,
            selected_months
    ):

        selected_months = {
            str(month).strip()
            for month in selected_months
            if str(month).strip()
        }

        self.database_selected_months = set(
            selected_months
        )

        all_months = set(
            self.database_available_months
        )

        if selected_months == all_months:

            self.database_proxy_model.clear_column_filter(
                self.DATABASE_COL_MONTH
            )

        elif not selected_months:

            # Không chọn giá trị nào thì không hiện dòng nào.
            self.database_proxy_model.set_column_filter(
                self.DATABASE_COL_MONTH,
                {"__NO_MONTH_SELECTED__"}
            )

        else:

            self.database_proxy_model.set_column_filter(
                self.DATABASE_COL_MONTH,
                selected_months
            )

        self.database_proxy_model.invalidateFilter()

        self.reset_date_filter_after_month_change()

        self.update_month_filter_button_text()
        self.update_select_all_visible_state()


    def update_month_filter_button_text(self):

        all_months = set(
            self.database_available_months
        )

        selected_months = set(
            self.database_selected_months
        )

        if (
                not all_months or
                selected_months == all_months
        ):
            text = "Filter Month ▼"

        elif len(selected_months) == 1:
            month = next(
                iter(selected_months)
            )

            text = f"Month: {month} ▼"

        elif len(selected_months) > 1:
            text = (
                f"Month: "
                f"{len(selected_months)} selected ▼"
            )

        else:
            text = "Month: None ▼"

        self.btn_filter_month.setText(
            text
        )

    def select_all_visible_rows(
            self,
            checked
    ):

        self.database_model.blockSignals(True)

        try:
            for proxy_row in range(
                    self.database_proxy_model.rowCount()
            ):

                proxy_index = (
                    self.database_proxy_model.index(
                        proxy_row,
                        self.DATABASE_COL_CHECK
                    )
                )

                source_index = (
                    self.database_proxy_model.mapToSource(
                        proxy_index
                    )
                )

                checkbox_item = (
                    self.database_model.item(
                        source_index.row(),
                        self.DATABASE_COL_CHECK
                    )
                )

                if checkbox_item is None:
                    continue

                checkbox_item.setCheckState(
                    Qt.Checked
                    if checked
                    else Qt.Unchecked
                )

        finally:
            self.database_model.blockSignals(False)

        self.database_table.viewport().update()


    def database_checkbox_changed(
            self,
            item
    ):

        if (
                item.column()
                != self.DATABASE_COL_CHECK
        ):
            return

        self.update_select_all_visible_state()

    def update_select_all_visible_state(self):

        visible_count = (
            self.database_proxy_model.rowCount()
        )

        checked_count = 0

        for proxy_row in range(
                visible_count
        ):

            proxy_index = (
                self.database_proxy_model.index(
                    proxy_row,
                    self.DATABASE_COL_CHECK
                )
            )

            source_index = (
                self.database_proxy_model.mapToSource(
                    proxy_index
                )
            )

            checkbox_item = (
                self.database_model.item(
                    source_index.row(),
                    self.DATABASE_COL_CHECK
                )
            )

            if (
                    checkbox_item is not None
                    and checkbox_item.checkState()
                    == Qt.Checked
            ):
                checked_count += 1

        self.chk_select_all_visible.blockSignals(
            True
        )

        try:
            # Chỉ hiện Checked khi toàn bộ dòng đang hiển thị
            # đều đã được chọn.
            all_visible_checked = (
                    visible_count > 0
                    and checked_count == visible_count
            )

            self.chk_select_all_visible.setChecked(
                all_visible_checked
            )

        finally:
            self.chk_select_all_visible.blockSignals(
                False
            )

    def show_date_filter_popup(self):

        available_dates = (
            self.get_visible_dates_for_filter()
        )

        if not available_dates:
            QMessageBox.information(
                self,
                "File Date",
                "Không có File Date để lọc."
            )

            return

        selected_dates = (
                self.database_selected_dates
                & set(available_dates)
        )

        # Khi chưa có trạng thái lựa chọn phù hợp,
        # mặc định chọn toàn bộ ngày đang hiện.
        if not selected_dates:
            selected_dates = set(
                available_dates
            )

        popup = ExcelFilterPopup(
            title="Filter File Date",
            parent=self
        )

        popup.set_values(
            available_dates,
            selected_dates
        )

        popup.filter_applied.connect(
            self.apply_date_filter
        )

        popup.exec_()

    def get_visible_dates_for_filter(self):

        dates = []

        for source_row in range(
                self.database_model.rowCount()
        ):

            source_index = (
                self.database_model.index(
                    source_row,
                    self.DATABASE_COL_DATE
                )
            )

            proxy_index = (
                self.database_proxy_model.mapFromSource(
                    source_index
                )
            )

            # Dòng đang được Proxy hiển thị.
            if proxy_index.isValid():

                date_item = (
                    self.database_model.item(
                        source_row,
                        self.DATABASE_COL_DATE
                    )
                )

                if date_item is not None:
                    dates.append(
                        date_item.text()
                    )

        return sorted(
            set(dates),
            reverse=True
        )

    def apply_date_filter(
            self,
            selected_dates
    ):

        selected_dates = {
            str(date).strip()
            for date in selected_dates
            if str(date).strip()
        }

        self.database_selected_dates = set(
            selected_dates
        )

        available_dates = set(
            self.get_dates_matching_month_filter()
        )

        if selected_dates == available_dates:

            self.database_proxy_model.clear_column_filter(
                self.DATABASE_COL_DATE
            )

        elif not selected_dates:

            self.database_proxy_model.set_column_filter(
                self.DATABASE_COL_DATE,
                {"__NO_DATE_SELECTED__"}
            )

        else:

            self.database_proxy_model.set_column_filter(
                self.DATABASE_COL_DATE,
                selected_dates
            )

        self.database_proxy_model.invalidateFilter()

        self.update_date_filter_button_text()
        self.update_select_all_visible_state()

    def get_dates_matching_month_filter(self):

        result = []

        selected_months = set(
            self.database_selected_months
        )

        all_months = set(
            self.database_available_months
        )

        for source_row in range(
                self.database_model.rowCount()
        ):

            month_item = (
                self.database_model.item(
                    source_row,
                    self.DATABASE_COL_MONTH
                )
            )

            date_item = (
                self.database_model.item(
                    source_row,
                    self.DATABASE_COL_DATE
                )
            )

            if (
                    month_item is None
                    or date_item is None
            ):
                continue

            month = month_item.text()
            file_date = date_item.text()

            if (
                    selected_months == all_months
                    or month in selected_months
            ):
                result.append(
                    file_date
                )

        return sorted(
            set(result),
            reverse=True
        )

    def update_date_filter_button_text(self):

        available_dates = set(
            self.get_dates_matching_month_filter()
        )

        selected_dates = set(
            self.database_selected_dates
        )

        if (
                not available_dates
                or selected_dates == available_dates
                or available_dates.issubset(
            selected_dates
        )
        ):
            text = "Filter File Date ▼"

        else:
            effective_selected = (
                    selected_dates
                    & available_dates
            )

            if len(effective_selected) == 1:

                file_date = next(
                    iter(effective_selected)
                )

                text = (
                    f"Date: {file_date} ▼"
                )

            elif len(effective_selected) > 1:

                text = (
                    f"Date: "
                    f"{len(effective_selected)} selected ▼"
                )

            else:

                text = "Date: None ▼"

        self.btn_filter_date.setText(
            text
        )

    def reset_date_filter_after_month_change(self):

        valid_dates = set(
            self.get_dates_matching_month_filter()
        )

        self.database_selected_dates = set(
            valid_dates
        )

        self.database_proxy_model.clear_column_filter(
            self.DATABASE_COL_DATE
        )

        self.database_proxy_model.invalidateFilter()

        self.update_date_filter_button_text()