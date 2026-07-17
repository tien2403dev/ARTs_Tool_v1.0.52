from PyQt5.QtWidgets import (
    QDialog,
    QFormLayout,
    QLineEdit,
    QPushButton,
    QMessageBox
)


class SenderDialog(QDialog):

    def __init__(
            self,
            parent=None,
            sender=None
    ):

        super().__init__(parent)

        self.sender = sender

        self.init_ui()

    def init_ui(self):

        if self.sender:

            self.setWindowTitle("Edit Sender")

        else:

            self.setWindowTitle("Add Sender")

        layout = QFormLayout()

        self.txt_user = QLineEdit()

        self.txt_name = QLineEdit()

        self.txt_password = QLineEdit()

        if self.sender:

            _, user, name, password = self.sender

            self.txt_user.setText(user)

            self.txt_name.setText(name)

            self.txt_password.setText(password)

        self.btn_save = QPushButton("Save")

        layout.addRow(
            "User ID",
            self.txt_user
        )

        layout.addRow(
            "Name",
            self.txt_name
        )

        layout.addRow(
            "Password",
            self.txt_password
        )

        layout.addWidget(
            self.btn_save
        )

        self.setLayout(layout)

        self.btn_save.clicked.connect(
            self.accept_data
        )

    def accept_data(self):

        if not self.txt_user.text().strip():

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
        if not self.txt_password.text().strip():

            QMessageBox.warning(
                self,
                "Error",
                "Password required!"
            )

            return

        self.accept()

    def get_data(self):

        return (

            self.txt_user.text().strip(),

            self.txt_name.text().strip(),

            self.txt_password.text().strip()

        )