from PyQt5.QtWidgets import (
    QDialog,
    QLabel,
    QVBoxLayout
)

from PyQt5.QtCore import Qt


class LoadingDialog(QDialog):

    def __init__(self):

        super().__init__()

        self.setWindowTitle(
            "Loading"
        )

        self.setFixedSize(
            300,
            120
        )

        self.setWindowFlag(
            Qt.WindowCloseButtonHint,
            False
        )

        layout = QVBoxLayout(self)

        label = QLabel(
            "Importing data...\nPlease wait."
        )

        label.setAlignment(
            Qt.AlignCenter
        )

        layout.addWidget(
            label
        )