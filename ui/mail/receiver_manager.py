from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QRadioButton,
    QMessageBox,
    QWidget,
    QHBoxLayout,
    QCheckBox,
    QTableWidgetItem
)
from ui.mail.receiver_dialog import ReceiverDialog


class ReceiverManager:

    def __init__(self, parent):

        self.parent = parent

        self.db = parent.db

        self.table = parent.receiver_table
        self.selected_receiver_id = None
        self.selected_receivers = []

    def on_receiver_selected(
            self,
            receiver_id,
            checked
    ):

        if checked:
            self.selected_receiver_id = receiver_id

            self.sync_radio_buttons()

    def on_receiver_checked(self, receiver_id, state):

        if state == Qt.Checked:

            if receiver_id not in self.selected_receivers:
                self.selected_receivers.append(receiver_id)

        else:

            if receiver_id in self.selected_receivers:
                self.selected_receivers.remove(receiver_id)

    def sync_radio_buttons(self):

        for row in range(self.table.rowCount()):
            receiver_id = int(
                self.table.item(
                    row,
                    0
                ).text()
            )

            container = self.table.cellWidget(
                row,
                4
            )

            radio = container.findChild(QRadioButton)

            radio.blockSignals(True)

            radio.setChecked(
                receiver_id == self.selected_receiver_id
            )

            radio.blockSignals(False)

    def save_config(self):

        self.db.reset_all_receivers()

        for receiver_id in self.selected_receivers:
            self.db.update_receiver_enable(
                receiver_id,
                1
            )

    # =====================================

    def load(self):

        receivers = self.db.get_receivers()

        self.table.setRowCount(len(receivers))

        self.selected_receivers = []

        for row, receiver in enumerate(receivers):

            receiver_id = receiver[0]

            self.table.setItem(row, 0, QTableWidgetItem(str(receiver_id)))
            self.table.setItem(row, 1, QTableWidgetItem(receiver[1]))
            self.table.setItem(row, 2, QTableWidgetItem(receiver[2]))
            self.table.setItem(row, 3, QTableWidgetItem(receiver[3]))

            chk = QCheckBox()

            enable = bool(receiver[4])

            chk.setChecked(enable)

            if enable:
                self.selected_receivers.append(receiver_id)

            container = QWidget()

            layout = QHBoxLayout()

            layout.addWidget(chk)

            layout.setAlignment(Qt.AlignCenter)

            layout.setContentsMargins(0, 0, 0, 0)

            container.setLayout(layout)

            self.table.setCellWidget(row, 4, container)

            chk.stateChanged.connect(
                lambda state, rid=receiver_id:
                self.on_receiver_checked(rid, state)
            )
        self.table.clearSelection()
        self.table.setCurrentCell(-1, -1)

    # =====================================

    def add(self):

        dialog = ReceiverDialog(self.parent)

        if dialog.exec_():

            emp, name, dep = dialog.get_data()

            self.db.add_receiver(

                emp,

                name,

                dep

            )

            self.load()

    # =====================================

    def edit(self):

        row = self.table.currentRow()

        if row < 0:

            QMessageBox.warning(

                self.parent,

                "Warning",

                "Please select receiver"

            )

            return

        receiver_id = int(

            self.table.item(

                row,

                0

            ).text()

        )

        receiver = self.db.get_receiver_by_id(

            receiver_id

        )

        if not receiver:

            QMessageBox.warning(

                self.parent,

                "Error",

                "Receiver not found"

            )

            return

        dialog = ReceiverDialog(

            self.parent,

            receiver

        )

        if dialog.exec_():

            emp, name, dep = dialog.get_data()

            self.db.update_receiver(

                receiver_id,

                emp,

                name,

                dep

            )

            self.load()

    # =====================================

    def delete(self):

        if not self.table.selectedItems():
            QMessageBox.warning(
                self.parent,
                "Warning",
                "Please select a receiver!"
            )
            return

        row = self.table.currentRow()

        receiver_id = int(
            self.table.item(row, 0).text()
        )

        reply = QMessageBox.question(
            self.parent,
            "Confirm",
            "Are you sure you want to delete this receiver?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply != QMessageBox.Yes:
            return

        self.db.delete_receiver(receiver_id)

        self.load()