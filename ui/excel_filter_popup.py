from PyQt5.QtCore import Qt, pyqtSignal

from PyQt5.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QCheckBox,
    QPushButton
)


class ExcelFilterPopup(QDialog):

    filter_applied = pyqtSignal(object)

    def __init__(
            self,
            title="Filter",
            parent=None
    ):

        super().__init__(parent)

        self.all_values = []
        self.selected_values = set()

        self.setWindowTitle(title)

        self.setModal(True)

        self.setMinimumWidth(330)
        self.setMinimumHeight(430)

        self.create_ui()

    def create_ui(self):

        main_layout = QVBoxLayout(self)

        main_layout.setContentsMargins(
            12,
            12,
            12,
            12
        )

        main_layout.setSpacing(10)

        title_label = QLabel(
            "Filter by value:"
        )

        title_label.setStyleSheet("""
            QLabel {
                font-size: 12px;
                font-weight: bold;
            }
        """)

        main_layout.addWidget(title_label)

        self.txt_search = QLineEdit()

        self.txt_search.setPlaceholderText(
            "Search"
        )

        self.txt_search.setFixedHeight(32)

        main_layout.addWidget(
            self.txt_search
        )

        self.chk_select_all = QCheckBox(
            "Select All"
        )

        self.chk_select_all.setTristate(False)

        main_layout.addWidget(
            self.chk_select_all
        )

        self.value_list = QListWidget()

        self.value_list.setMinimumHeight(250)

        main_layout.addWidget(
            self.value_list
        )

        button_layout = QHBoxLayout()

        self.btn_ok = QPushButton("OK")
        self.btn_cancel = QPushButton("Cancel")

        self.btn_ok.setFixedHeight(34)
        self.btn_cancel.setFixedHeight(34)

        self.btn_ok.setStyleSheet("""
            QPushButton {
                background-color: #0078D7;
                color: white;
                border: none;
                border-radius: 4px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #1E90FF;
            }
        """)

        self.btn_cancel.setStyleSheet("""
            QPushButton {
                background-color: #F2F2F2;
                color: #202020;
                border: 1px solid #B0B0B0;
                border-radius: 4px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #E5E5E5;
            }
        """)

        button_layout.addWidget(
            self.btn_ok
        )

        button_layout.addWidget(
            self.btn_cancel
        )

        main_layout.addLayout(
            button_layout
        )

        self.txt_search.textChanged.connect(
            self.filter_value_list
        )

        self.chk_select_all.clicked.connect(
            self.select_all_changed
        )

        self.value_list.itemChanged.connect(
            self.update_select_all_state
        )

        self.btn_ok.clicked.connect(
            self.apply_filter
        )

        self.btn_cancel.clicked.connect(
            self.reject
        )

    def set_values(
            self,
            values,
            selected_values=None
    ):

        self.all_values = sorted(
            {
                str(value)
                for value in values
                if value is not None
            },
            reverse=True
        )

        if selected_values is None:
            self.selected_values = set(
                self.all_values
            )
        else:
            self.selected_values = {
                str(value)
                for value in selected_values
            }

        self.rebuild_list()

    def rebuild_list(self):

        self.value_list.blockSignals(True)

        self.value_list.clear()

        search_text = (
            self.txt_search
            .text()
            .strip()
            .lower()
        )

        for value in self.all_values:

            if (
                    search_text and
                    search_text not in value.lower()
            ):
                continue

            item = QListWidgetItem(value)

            item.setFlags(
                item.flags() |
                Qt.ItemIsUserCheckable
            )

            item.setCheckState(
                Qt.Checked
                if value in self.selected_values
                else Qt.Unchecked
            )

            self.value_list.addItem(item)

        self.value_list.blockSignals(False)

        self.update_select_all_state()

    def filter_value_list(
            self,
            _text
    ):

        self.save_current_selection()

        self.rebuild_list()

    def save_current_selection(self):

        visible_values = set()

        for row in range(
                self.value_list.count()
        ):

            item = self.value_list.item(row)

            value = item.text()

            visible_values.add(value)

            if item.checkState() == Qt.Checked:
                self.selected_values.add(value)
            else:
                self.selected_values.discard(value)

    def select_all_changed(
            self,
            checked
    ):

        self.value_list.blockSignals(True)

        try:
            for row in range(
                    self.value_list.count()
            ):

                item = self.value_list.item(row)

                item.setCheckState(
                    Qt.Checked
                    if checked
                    else Qt.Unchecked
                )

                value = item.text()

                if checked:
                    self.selected_values.add(
                        value
                    )
                else:
                    self.selected_values.discard(
                        value
                    )

        finally:
            self.value_list.blockSignals(False)

    def update_select_all_state(self):

        total_count = (
            self.value_list.count()
        )

        checked_count = 0

        for row in range(
                total_count
        ):

            item = self.value_list.item(row)

            if (
                    item.checkState()
                    == Qt.Checked
            ):
                checked_count += 1

        self.chk_select_all.blockSignals(
            True
        )

        try:
            all_checked = (
                    total_count > 0
                    and checked_count == total_count
            )

            self.chk_select_all.setChecked(
                all_checked
            )

        finally:
            self.chk_select_all.blockSignals(
                False
            )

    def save_current_selection_without_signal(self):

        for row in range(
                self.value_list.count()
        ):

            item = self.value_list.item(row)

            if item.checkState() == Qt.Checked:
                self.selected_values.add(
                    item.text()
                )
            else:
                self.selected_values.discard(
                    item.text()
                )

    def apply_filter(self):

        search_text = (
            self.txt_search
            .text()
            .strip()
            .lower()
        )

        # Lưu trạng thái checkbox đang hiển thị.
        self.save_current_selection()

        if search_text:

            # Khi có nội dung Search:
            # chỉ lấy những giá trị đang hiển thị
            # và đang được tick.
            selected_values = set()

            for row in range(
                    self.value_list.count()
            ):

                item = self.value_list.item(row)

                if (
                        item.checkState()
                        == Qt.Checked
                ):
                    selected_values.add(
                        item.text()
                    )

        else:

            # Không Search thì lấy toàn bộ lựa chọn.
            selected_values = set(
                self.selected_values
            )

        self.filter_applied.emit(
            selected_values
        )

        self.accept()