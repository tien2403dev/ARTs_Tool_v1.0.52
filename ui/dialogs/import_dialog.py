from PyQt5.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QPushButton,
    QDateEdit,
    QLabel
)
from PyQt5.QtCore import Qt
from PyQt5.QtCore import (
    QDate
)
from PyQt5.QtWidgets import (
    QMessageBox,
    QFileDialog
)
import os
class ImportDialog(QDialog):

    def __init__(self):

        super().__init__()

        self.setWindowTitle(
            "Import Log"
        )
        self.resize(
            300,
            200
        )

        self.selected_date = None
        self.selected_folder = None

        layout = QVBoxLayout(self)

        self.date_edit = QDateEdit()
        self.setStyleSheet("""
            QComboBox {
                background-color: white;
                border: 1px solid #C0C0C0;
                border-radius: 4px;
                padding-left: 5px;
            }
        """)
        self.date_edit.setDisplayFormat("yyyy-MM-dd")
        self.date_edit.setMinimumHeight(32)
        self.date_edit.setMinimumWidth(180)

        self.log_title = QLabel(
            "Chọn ngày cần lấy log"
        )
        self.log_title.setStyleSheet(
            """
            font-weight: bold;
            font-size: 12px;
            """
        )

        self.date_edit.setCalendarPopup(
            True
        )

        self.date_edit.setDate(
            QDate.currentDate()
        )
        layout.addWidget(
            self.log_title,
            alignment=Qt.AlignCenter
        )

        layout.addWidget(
            self.date_edit,
            alignment=Qt.AlignCenter
        )


        self.select_btn = QPushButton(
            "Select Folder"
        )
        self.select_btn.setMinimumHeight(32)
        self.select_btn.setFixedWidth(120)
        self.select_btn.setStyleSheet("""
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

        layout.addWidget(
            self.select_btn,
            alignment=Qt.AlignCenter
        )

        self.cancel_btn = QPushButton(
            "Cancel"
        )
        self.cancel_btn.setMinimumHeight(32)
        self.cancel_btn.setFixedWidth(120)
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #D13438;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 5px;
            }

            QPushButton:hover {
                background-color: #E74856;
            }

            QPushButton:pressed {
                background-color: #A4262C;
            }
        """)

        layout.addWidget(
            self.cancel_btn,
            alignment = Qt.AlignCenter
        )
        self.select_btn.clicked.connect(
            self.select_folder
        )

        self.cancel_btn.clicked.connect(
            self.reject
        )

    def select_folder(self):

        folder = QFileDialog.getExistingDirectory(
            self,
            "Select Root Folder"
        )

        if not folder:
            return

        selected_date = (
            self.date_edit
            .date()
            .toString("yyyy-MM-dd")
        )

        has_file = False

        for root, dirs, files in os.walk(folder):

            for file_name in files:

                if (
                        file_name.lower().endswith(".txt")
                        and file_name.startswith(selected_date)
                ):
                    has_file = True
                    break

            if has_file:
                break

        if not has_file:
            QMessageBox.warning(
                self,
                "Date Not Found",
                f"Folder đã chọn không có file log ngày {selected_date}"
            )

            return

        self.selected_folder = folder
        self.selected_date = selected_date

        self.accept()