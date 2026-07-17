from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout,
    QLineEdit, QTextEdit, QTextBrowser,
    QPushButton, QLabel, QMessageBox,
    QFrame
)
from PyQt5.QtWidgets import QSizePolicy
class EmailTemplateDialog(QDialog):

    def __init__(self, db, parent=None):
        super().__init__(parent)

        self.db = db
        self.template = None

        self.setWindowTitle("Customize Email Template")
        self.resize(600, 560)

        self.init_ui()
        self.load_template()
        self.load_mail_preview()

    def init_ui(self):
        self.setMinimumSize(760, 700)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(24, 22, 24, 18)
        main_layout.setSpacing(12)

        self.setStyleSheet("""
            QDialog {
                background-color: #f5f7fb;
                font-size: 13px;
            }

            QLabel {
                color: #1f2937;
                font-size: 13px;
            }

            QLabel#FieldTitle {
                color: #0d47a1;
                font-weight: 600;
                font-size: 14px;
            }

            QLabel#Required {
                color: #d32f2f;
                font-weight: bold;
            }

            QLineEdit, QTextEdit, QTextBrowser {
                background-color: white;
                border: 1px solid #cfd8dc;
                border-radius: 6px;
                padding: 8px;
                font-size: 13px;
            }

            QLineEdit:focus, QTextEdit:focus, QTextBrowser:focus {
                border: 2px solid #0d6efd;
            }

            QPushButton#SaveButton,
            QPushButton#CloseButton {
                min-width: 120px;
                height: 36px;
                border-radius: 6px;
                font-size: 13px;
                padding-left: 18px;
                padding-right: 18px;
            }

            QPushButton#SaveButton {
                background-color: #0d6efd;
                color: white;
                border: 1px solid #0d6efd;
                font-weight: 600;
            }

            QPushButton#SaveButton:hover {
                background-color: #0b5ed7;
            }

            QPushButton#CloseButton {
                background-color: white;
                color: #0d47a1;
                border: 1px solid #0d6efd;
            }

            QPushButton#CloseButton:hover {
                background-color: #eef5ff;
            }
        """)

        # SUBJECT
        subject_row = QHBoxLayout()

        lbl_subject = QLabel("Subject")
        lbl_subject.setObjectName("FieldTitle")

        lbl_subject_required = QLabel("*")
        lbl_subject_required.setObjectName("Required")

        subject_row.addWidget(lbl_subject)
        subject_row.addWidget(lbl_subject_required)
        subject_row.addStretch()

        self.txt_subject = QLineEdit()

        main_layout.addLayout(subject_row)
        main_layout.addWidget(self.txt_subject)

        # HEADING
        heading_row = QHBoxLayout()

        lbl_heading = QLabel("Heading")
        lbl_heading.setObjectName("FieldTitle")

        # lbl_heading_required = QLabel("*")
        # lbl_heading_required.setObjectName("Required")

        heading_row.addWidget(lbl_heading)
        # heading_row.addWidget(lbl_heading_required)
        heading_row.addStretch()

        self.txt_heading = QTextEdit()
        self.txt_heading.setFixedHeight(60)

        main_layout.addLayout(heading_row)
        main_layout.addWidget(self.txt_heading)

        # BODY PREVIEW
        body_row = QHBoxLayout()
        body_row.setContentsMargins(0, 0, 0, 0)

        lbl_body_title = QLabel("Body Preview")
        lbl_body_title.setObjectName("FieldTitle")

        lbl_body_info = QLabel("(auto-generated)")
        lbl_body_info.setStyleSheet("color: #6b7280;")

        body_row.addWidget(lbl_body_title)
        body_row.addSpacing(16)
        body_row.addWidget(lbl_body_info)
        body_row.addStretch()

        self.txt_body_preview = QTextBrowser()
        self.txt_body_preview.setOpenExternalLinks(False)
        self.txt_body_preview.setMinimumHeight(260)
        self.txt_body_preview.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Expanding
        )

        main_layout.addLayout(body_row)
        main_layout.addWidget(self.txt_body_preview, 1)

        # CLOSING
        lbl_closing = QLabel("Closing")
        lbl_closing.setObjectName("FieldTitle")

        self.txt_closing = QTextEdit()
        self.txt_closing.setFixedHeight(60)
        self.txt_closing.setStyleSheet("""
            font-size: 11pt;
        """)

        main_layout.addWidget(lbl_closing)
        main_layout.addWidget(self.txt_closing)

        # LINE
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setFrameShadow(QFrame.Sunken)

        main_layout.addWidget(line)

        # BUTTONS
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self.btn_close = QPushButton("Close")
        self.btn_close.setObjectName("CloseButton")
        self.btn_close.clicked.connect(self.close)

        self.btn_save = QPushButton("Save")
        self.btn_save.setObjectName("SaveButton")
        self.btn_save.clicked.connect(self.save_template)

        button_layout.addWidget(self.btn_close)
        button_layout.addWidget(self.btn_save)

        main_layout.addLayout(button_layout)

        self.setLayout(main_layout)


    def load_template(self):

        self.template = self.db.get_active_template()

        if not self.template:
            QMessageBox.warning(self, "Warning", "No template found in database")
            return

        self.txt_subject.setText(self.template.get("subject", ""))
        self.txt_heading.setText(self.template.get("heading", ""))
        self.txt_closing.setPlainText(self.template.get("closing", ""))

    def save_template(self):

        subject = self.txt_subject.text().strip()
        heading = self.txt_heading.toPlainText().strip()
        closing = self.txt_closing.toPlainText().strip()

        if not subject:
            QMessageBox.warning(
                self,
                "Error",
                "Subject is required"
            )
            return

        self.db.update_template(
            self.template["id"],
            subject,
            heading,
            closing
        )

        QMessageBox.information(
            self,
            "Success",
            "Template saved successfully"
        )

        self.accept()
    def load_mail_preview(self):
        preview = self.db.build_alarm_email_for_preview()

        if not preview:
            self.txt_body_preview.setHtml("""
                <div style="font-family: Arial; color: #666;">
                    Không có slot lỗi từ 3 lần trở lên trong ngày hôm trước.
                    <br><br>
                    Email sẽ không được gửi.
                </div>
            """)
            return

        self.txt_body_preview.setHtml(
            preview["html"]
        )