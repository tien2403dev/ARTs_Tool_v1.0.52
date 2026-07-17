from PyQt5.QtWidgets import (
    QDialog,
    QFormLayout,
    QLineEdit,
    QPushButton,
    QMessageBox
)


class ReceiverDialog(QDialog):

    def __init__(self, parent=None, receiver=None):

        super().__init__(parent)

        self.receiver = receiver

        self.init_ui()

    def init_ui(self):

        self.setWindowTitle(
            "Edit Receiver" if self.receiver else "Add Receiver"
        )

        layout = QFormLayout()

        self.txt_emp = QLineEdit()

        self.txt_name = QLineEdit()

        self.txt_department = QLineEdit()

        if self.receiver:

            _, emp, name, department, *_ = self.receiver

            self.txt_emp.setText(emp)

            self.txt_name.setText(name)

            self.txt_department.setText(department)

        btn_save = QPushButton("Save")

        layout.addRow(
            "User ID",
            self.txt_emp
        )

        layout.addRow(
            "Name",
            self.txt_name
        )

        layout.addRow(
            "Department",
            self.txt_department
        )

        layout.addWidget(
            btn_save
        )

        self.setLayout(layout)

        btn_save.clicked.connect(
            self.accept_data
        )

    def accept_data(self):

        if not self.txt_emp.text().strip():

            QMessageBox.warning(
                self,
                "Error",
                "User ID required!"
            )

            return

        if not self.txt_name.text().strip():

            QMessageBox.warning(
                self,
                "Error",
                "Name required!"
            )

            return
        if not self.txt_department.text().strip():

            QMessageBox.warning(
                self,
                "Error",
                "Department required!"
            )

            return

        self.accept()

    def get_data(self):

        return (

            self.txt_emp.text().strip(),

            self.txt_name.text().strip(),

            self.txt_department.text().strip()

        )