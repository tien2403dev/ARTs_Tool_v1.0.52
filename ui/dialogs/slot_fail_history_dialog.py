from PyQt5.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QLabel,
    QTableWidget,
    QTableWidgetItem
)

from services.sqlite_service import SQLiteService
class SlotFailHistoryDialog(
    QDialog
):

    def __init__(
            self,
            eqp,
            handler,
            zone,
            slot,
            date_from,
            date_to,
            parent=None
    ):

        super().__init__(parent)

        self.setWindowTitle(
            "Slot Fail History"
        )

        self.resize(
            1200,
            700
        )

        layout = QVBoxLayout()

        # ===== Title =====

        title = QLabel(
            f"Slot fail history: "
            f"EQP: {eqp}    "
            f"HANDLER: {handler}    "
            f"ZONE: {zone}    "
            f"SLOT: {slot}"
        )

        title.setStyleSheet(
            """
            font-size:12px;
            font-weight:bold;
            """
        )

        layout.addWidget(title)

        # ===== Table =====

        self.table = QTableWidget()

        self.table.setColumnCount(6)

        self.table.setHorizontalHeaderLabels(
            [
                "FILE DATE",
                "DATETIME",
                "MODEL",
                "LOT ID",
                "SCRAP",
                "FAIL QTY"
            ]
        )

        layout.addWidget(
            self.table
        )

        self.setLayout(
            layout
        )

        db = SQLiteService()

        df = db.get_slot_fail_history(
            date_from=date_from,
            date_to=date_to,
            eqp=eqp,
            handler=handler,
            zone=zone,
            slot=slot
        )

        self.populate_table(df)

    def populate_table(
            self,
            df
    ):
        self.table.setRowCount(
            len(df)
        )

        for row_idx, row in enumerate(
                df.itertuples(index=False)
        ):
            self.table.setItem(
                row_idx,
                0,
                QTableWidgetItem(
                    str(row.File_Date)
                )
            )

            self.table.setItem(
                row_idx,
                1,
                QTableWidgetItem(
                    str(row.Datetime)
                )
            )

            self.table.setItem(
                row_idx,
                2,
                QTableWidgetItem(
                    str(row.Model)
                )
            )

            self.table.setItem(
                row_idx,
                3,
                QTableWidgetItem(
                    str(row.LOTID)
                )
            )

            self.table.setItem(
                row_idx,
                4,
                QTableWidgetItem(
                    str(row.SCRAP)
                )
            )

            self.table.setItem(
                row_idx,
                5,
                QTableWidgetItem(
                    str(row.Fail)
                )
            )

        self.table.resizeColumnsToContents()