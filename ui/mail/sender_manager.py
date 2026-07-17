from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QWidget,
    QMessageBox,
    QDialog,
    QFormLayout,
    QLineEdit,
    QPushButton,
    QHBoxLayout,
    QRadioButton,
    QTableWidgetItem
)
from ui.mail.sender_dialog import SenderDialog

class SenderManager:

    def __init__(self, parent):

        self.parent = parent

        self.db = parent.db

        self.table = parent.sender_table

        self.selected_sender_id = None

    # ==========================================================
    # LOAD
    # ==========================================================

    def load(self):

        senders = self.db.get_senders()

        self.table.setRowCount(len(senders))

        for i, row in enumerate(senders):

            sender_id = row[0]

            self.table.setItem(i, 0, QTableWidgetItem(str(sender_id)))
            self.table.setItem(i, 1, QTableWidgetItem(row[1]))
            self.table.setItem(i, 2, QTableWidgetItem(row[2]))

            radio = QRadioButton()

            is_enable = bool(row[4])

            if is_enable:
                self.selected_sender_id = sender_id

            radio.setChecked(is_enable)

            container = QWidget()

            layout = QHBoxLayout()

            layout.addWidget(radio)

            layout.setAlignment(Qt.AlignCenter)

            layout.setContentsMargins(0, 0, 0, 0)

            container.setLayout(layout)

            self.table.setCellWidget(i, 3, container)

            radio.toggled.connect(
                lambda checked,
                       sid=sender_id:
                self.on_sender_selected(
                    sid,
                    checked
                )
            )
        self.table.clearSelection()
        self.table.setCurrentCell(-1, -1)

    # ==========================================================
    # ADD
    # ==========================================================

    def add(self):

        dialog = SenderDialog(self.parent)

        if dialog.exec_():
            user, name, password = dialog.get_data()

            self.db.add_sender(

                user,

                name,

                password,

                0

            )

            self.load()

    # ==========================================================
    # EDIT
    # ==========================================================

    def edit(self):

        if not self.table.selectedItems():
            QMessageBox.warning(
                self.parent,
                "Warning",
                "Please select a sender!"
            )
            return

        row = self.table.currentRow()

        sender_id = int(
            self.table.item(
                row,
                0
            ).text()
        )

        sender = self.db.get_sender_by_id(
            sender_id
        )

        if not sender:
            QMessageBox.warning(
                self.parent,
                "Error",
                "Sender not found!"
            )
            return

        dialog = SenderDialog(
            self.parent,
            sender
        )

        if dialog.exec_():
            user, name, password = dialog.get_data()

            self.db.update_sender(
                sender_id,
                user,
                name,
                password
            )

            self.load()

    # ==========================================================
    # DELETE
    # ==========================================================

    def delete(self):

        if not self.table.selectedItems():
            QMessageBox.warning(
                self.parent,
                "Warning",
                "Please select a sender!"
            )
            return

        row = self.table.currentRow()

        sender_id = int(
            self.table.item(
                row,
                0
            ).text()
        )

        reply = QMessageBox.question(
            self.parent,
            "Confirm Delete",
            "Are you sure you want to delete this sender?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply != QMessageBox.Yes:
            return

        self.db.delete_sender(sender_id)

        self.load()

    # ==========================================================
    # SAVE CONFIG
    # ==========================================================

    def save_config(self):

        self.db.reset_all_senders()

        if self.selected_sender_id:

            self.db.update_sender_enable(
                self.selected_sender_id,
                1
            )

        self.load()

    def on_sender_selected(
            self,
            sender_id,
            checked
    ):

        if checked:
            self.selected_sender_id = sender_id

            self.sync_radio_buttons()

    def sync_radio_buttons(self):

        for row in range(
                self.table.rowCount()
        ):
            sender_id = int(
                self.table.item(
                    row,
                    0
                ).text()
            )

            container = self.table.cellWidget(
                row,
                3
            )

            radio = container.findChild(
                QRadioButton
            )

            radio.blockSignals(True)

            radio.setChecked(
                sender_id == self.selected_sender_id
            )

            radio.blockSignals(False)