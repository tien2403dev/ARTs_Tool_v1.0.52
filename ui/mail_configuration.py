from PyQt5.QtCore import QTime
from PyQt5.QtWidgets import *
from services.mail_database import MailDatabase
from PyQt5.QtWidgets import QCheckBox, QWidget, QHBoxLayout
import traceback
from PyQt5.QtWidgets import QMessageBox
from ui.mail.receiver_manager import ReceiverManager
from ui.mail.sender_manager import SenderManager
from services.mail_service import MailService
from ui.dialogs.email_template_dialog import EmailTemplateDialog
from PyQt5.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QTextBrowser, QPushButton
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import QFormLayout
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QTextBrowser, QPushButton, QFormLayout,
    QWidget, QFrame
)
class MailConfiguration(QWidget):

    def __init__(self):
        super().__init__()

        self.db = MailDatabase()
        self.mail_service = MailService()
        self.init_ui()

        self.init_manager()

        self.init_signal()

        self.load_data()
        self.load_history()

    def init_manager(self):
        self.sender_manager = SenderManager(self)

        self.receiver_manager = ReceiverManager(self)

    def init_signal(self):
        # ===== Sender =====

        self.btn_add_sender.clicked.connect(
            self.sender_manager.add
        )

        self.btn_edit_sender.clicked.connect(
            self.sender_manager.edit
        )

        self.btn_delete_sender.clicked.connect(
            self.sender_manager.delete
        )

        # ===== Receiver =====

        self.btn_add_receiver.clicked.connect(
            self.receiver_manager.add
        )

        self.btn_edit_receiver.clicked.connect(
            self.receiver_manager.edit
        )

        self.btn_delete_receiver.clicked.connect(
            self.receiver_manager.delete
        )

        #=====CONFIGURATION\
        self.btn_save_configuration.clicked.connect(
            self.save_configuration
        )
        #===== TEST LOGIN
        self.btn_test_login.clicked.connect(
            self.test_login
        )
        #=====TEST SEND MAIL
        self.btn_test_send.clicked.connect(
            self.test_send_mail
        )
        self.btn_customize.clicked.connect(
            self.open_email_template
        )
        self.btn_send_mail.clicked.connect(
            self.send_alarm_mail
        )
        self.history_table.cellDoubleClicked.connect(
            self.show_history_detail
        )


    def save_configuration(self):
        self.sender_manager.save_config()

        self.receiver_manager.save_config()

        self.save_scheduler()
        self.mail_service.clear_session()

        QMessageBox.information(
            self,
            "Success",
            "Configuration saved."
        )

    def set_button_style(self, button, color):
        button.setFixedSize(120, 32)

        button.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                color: white;
                border: none;
                border-radius: 4px;
                font-weight: bold;
            }}

            QPushButton:hover {{
                background-color: {self.lighten_color(color)};
            }}

            QPushButton:pressed {{
                background-color: {self.darken_color(color)};
            }}
        """)
    # def set_button_style(self, button, color):
    #     button.setFixedSize(120, 32)
    #     button.setCursor(Qt.PointingHandCursor)
    #
    #     button.setStyleSheet(f"""
    #         QPushButton {{
    #             background-color: {color};
    #             color: white;
    #             border: 1px solid {color};
    #             border-radius: 4px;
    #             font-weight: bold;
    #             padding: 4px 12px;
    #             outline: none;
    #         }}
    #
    #         QPushButton:hover {{
    #             background-color: {self.lighten_color(color)};
    #             border: 1px solid {self.lighten_color(color)};
    #         }}
    #
    #         QPushButton:pressed {{
    #             background-color: {self.darken_color(color)};
    #             border: 1px solid {self.darken_color(color)};
    #         }}
    #
    #         QPushButton:focus {{
    #             outline: none;
    #             border: 1px solid {color};
    #         }}
    #
    #         QPushButton:disabled {{
    #             background-color: #c8c8c8;
    #             border: 1px solid #c8c8c8;
    #             color: white;
    #         }}
    #     """)

    def lighten_color(self, color):
        mapping = {
            "#28a745": "#34c759",
            "#ffc107": "#ffcd39",
            "#dc3545": "#e55361",
            "#007bff": "#3395ff",
            "#6c757d": "#868e96",
            "#17a2b8": "#3fc3d9"
        }

        return mapping.get(color, color)

    def darken_color(self, color):
        mapping = {
            "#28a745": "#218838",
            "#ffc107": "#d39e00",
            "#dc3545": "#bd2130",
            "#007bff": "#0069d9",
            "#6c757d": "#5a6268",
            "#17a2b8": "#138496"
        }

        return mapping.get(color, color)

    def init_ui(self):

        self.sender_enable_cache = {}
        main_layout = QVBoxLayout()

        title = QLabel("MAIL CONFIGURATION")
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        main_layout.addWidget(title)

        # ================= SENDER =================
        self.sender_table = QTableWidget()
        self.sender_table.setColumnCount(4)
        self.sender_table.setHorizontalHeaderLabels(["ID", "User ID", "Name", "Enable"])

        self.btn_add_sender = QPushButton("Add")
        self.btn_edit_sender = QPushButton("Edit")
        self.btn_delete_sender = QPushButton("Delete")

        sender_box = QVBoxLayout()
        sender_label = QLabel("SENDER")
        sender_label.setStyleSheet("font-weight: bold;")

        sender_box.addWidget(sender_label)
        sender_box.addWidget(self.sender_table)

        sender_btn = QHBoxLayout()
        sender_btn.addWidget(self.btn_add_sender)
        sender_btn.addWidget(self.btn_edit_sender)
        sender_btn.addWidget(self.btn_delete_sender)

        sender_box.addLayout(sender_btn)

        sender_widget = QWidget()
        sender_widget.setFixedWidth(435)
        sender_widget.setLayout(sender_box)

        # ================= RECEIVER =================
        self.receiver_table = QTableWidget()
        self.receiver_table.setColumnCount(5)
        self.receiver_table.setHorizontalHeaderLabels([
            "ID",
            "User ID",
            "Name",
            "Department",
            "Enable"
        ])

        self.btn_add_receiver = QPushButton("Add")
        self.btn_edit_receiver = QPushButton("Edit")
        self.btn_delete_receiver = QPushButton("Delete")

        receiver_box = QVBoxLayout()
        receiver_label = QLabel("RECEIVER")
        receiver_label.setStyleSheet("font-weight: bold;")
        receiver_box.addWidget(receiver_label)
        receiver_box.addWidget(self.receiver_table)

        receiver_btn = QHBoxLayout()
        receiver_btn.addWidget(self.btn_add_receiver)
        receiver_btn.addWidget(self.btn_edit_receiver)
        receiver_btn.addWidget(self.btn_delete_receiver)

        receiver_box.addLayout(receiver_btn)

        receiver_widget = QWidget()
        receiver_widget.setFixedWidth(535)
        receiver_widget.setLayout(receiver_box)

        # ================= SCHEDULER =================
        self.chk_auto = QCheckBox("Enable Auto Mail")

        self.time_edit = QTimeEdit()
        self.time_edit.setDisplayFormat("HH:mm")
        self.time_edit.setFixedWidth(120)

        self.btn_save_configuration = QPushButton("Save Configuration")

        scheduler_box = QVBoxLayout()

        title = QLabel("SCHEDULER")
        title.setStyleSheet("font-weight: bold;")

        scheduler_box.addWidget(title)

        scheduler_box.addSpacing(20)

        scheduler_box.addWidget(self.chk_auto)

        scheduler_box.addSpacing(15)

        scheduler_box.addWidget(QLabel("Send Time"))

        scheduler_box.addWidget(self.time_edit)

        # Đẩy nút Save xuống đáy
        scheduler_box.addStretch()

        scheduler_box.addWidget(self.btn_save_configuration)

        scheduler_widget = QWidget()
        scheduler_widget.setFixedWidth(300)
        scheduler_widget.setLayout(scheduler_box)

        # ================= TOP ROW (3 CỘT) =================
        top_layout = QHBoxLayout()
        top_layout.addWidget(sender_widget)
        top_layout.addWidget(receiver_widget)
        top_layout.addWidget(scheduler_widget)
        top_layout.addStretch()

        # ================= HISTORY TABLE =================
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(7)
        self.history_table.setHorizontalHeaderLabels([
            "ID",
            "File Date",
            "Time",
            "Sender",
            "Receiver",
            "Result",
            "Detail"
        ])

        history_label = QLabel("MAIL HISTORY")
        history_label.setStyleSheet("font-size: 14px; font-weight: bold;")

        # ================= FINAL =================
        main_layout.addLayout(top_layout)


        # ================= ACTION BUTTON =================
        action_layout = QHBoxLayout()

        self.btn_test_login = QPushButton("Test Login")
        self.btn_test_send = QPushButton("Test Send Mail")
        self.btn_customize = QPushButton("Customize Email")
        self.btn_send_mail = QPushButton("Send Mail")

        action_layout.addWidget(self.btn_test_login)
        # action_layout.addWidget(self.btn_test_send)
        action_layout.addWidget(self.btn_customize)
        # action_layout.addWidget(self.btn_send_mail)

        # Đẩy phần trống sang bên phải
        action_layout.addStretch()

        main_layout.addLayout(action_layout)

        main_layout.addSpacing(10)
        # Test Login
        self.set_button_style(
            self.btn_test_login,
            "#007bff"  # Cyan
        )

        # Test Send Mail
        self.set_button_style(
            self.btn_test_send,
            "#007bff"  # Orange
        )

        # Preview
        self.set_button_style(
            self.btn_customize,
            "#007bff"  # Gray
        )

        # Send Mail
        self.set_button_style(
            self.btn_send_mail,
            "#007bff"  # Green
        )


        main_layout.addWidget(history_label)
        main_layout.addWidget(self.history_table)
        # ===== Button Style =====

        # Sender
        self.set_button_style(self.btn_add_sender, "#007bff")  # Green
        self.set_button_style(self.btn_edit_sender, "#007bff")  # Orange
        self.set_button_style(self.btn_delete_sender, "#007bff")  # Red

        # Receiver
        self.set_button_style(self.btn_add_receiver, "#007bff")
        self.set_button_style(self.btn_edit_receiver, "#007bff")
        self.set_button_style(self.btn_delete_receiver, "#007bff")



        # Save Configuration
        self.set_button_style(self.btn_save_configuration, "#007bff")
        self.setLayout(main_layout)



    def load_data(self):

        self.sender_manager.load()
        self.receiver_manager.load()

        self.load_scheduler()
    def load_scheduler(self):
        config = self.db.get_scheduler()

        if not config:
            return

        enable, send_time = config

        self.chk_auto.setChecked(bool(enable))

        h, m = map(int, send_time.split(":"))

        self.time_edit.setTime(
            QTime(h, m)
        )

    def save_scheduler(self):
        enable = 1 if self.chk_auto.isChecked() else 0

        send_time = self.time_edit.time().toString("HH:mm")

        self.db.update_scheduler(
            enable,
            send_time
        )

    #====TEST LOGIN
    def test_login(self):

        sender = self.db.get_enable_sender()

        if not sender:
            QMessageBox.warning(
                self,
                "Warning",
                "Please enable one sender."
            )
            return

        user_id, name, password = sender

        success, result = self.mail_service.login(
            user_id,
            password
        )

        if success:

            QMessageBox.information(
                self,
                "Success",
                f"Login successful.\n\n"
                f"User : {result['name_vn']}"
            )

        else:

            QMessageBox.critical(
                self,
                "Failed",
                result
            )

    def test_send_mail(self):

        sender = self.db.get_enable_sender()

        if not sender:
            QMessageBox.warning(

                self,

                "Warning",

                "Please enable one sender."

            )

            return

        receivers = self.db.get_enable_receivers()

        if not receivers:
            QMessageBox.warning(

                self,

                "Warning",

                "Please enable receiver."

            )

            return

        user_id, name, password = sender

        success, msg = self.mail_service.ensure_login(

            user_id,

            password

        )

        if not success:
            QMessageBox.critical(

                self,

                "Login",

                str(msg)

            )

            return

        success, msg = self.mail_service.send_mail(

            receivers,

            subject="Python Test",

            html="<p>Hello test Python</p>",

            text="Hello test Python"

        )

        if success:

            QMessageBox.information(

                self,

                "Success",

                "Mail sent successfully."

            )

        else:

            QMessageBox.critical(

                self,

                "Error",

                str(msg)

            )
    ####TEMPLATE EMAIL


    def open_email_template(self):

        try:
            # dialog = EmailTemplateDialog(self.mail_service.db, self)
            dialog = EmailTemplateDialog(self.db, self)
            dialog.exec_()

        except Exception as e:
            traceback.print_exc()
            QMessageBox.critical(self, "Error", str(e))

    def send_alarm_mail(self):
        sender_text = ""
        receiver_text = ""
        file_date = ""

        try:
            sender = self.db.get_enable_sender()

            if not sender:
                QMessageBox.warning(
                    self,
                    "Warning",
                    "Vui lòng chọn người gửi."
                )
                return

            receivers = self.db.get_enable_receivers()

            if not receivers:
                QMessageBox.warning(
                    self,
                    "Warning",
                    "Vui lòng chọn người nhận."
                )
                return

            file_date = self.db.get_yesterday_file_date()

            # Kiểm tra ngày đó đã gửi mail thành công chưa
            if self.db.is_alarm_mail_sent(file_date):
                QMessageBox.information(
                    self,
                    "Already Sent",
                    f"Email của ngày {self.db.format_file_date(file_date)} đã được gửi trước đó.\nMail sẽ không gửi lại lần nữa."
                )
                return

            email_data = self.db.build_alarm_email_for_send(file_date)

            if not email_data:
                QMessageBox.information(
                    self,
                    "No Data",
                    "No slot fail from 3 consecutive times yesterday.\nMail will not be sent."
                )
                return

            user_id, name, password = sender
            sender_text = f"{name}({user_id})"

            receiver_text = ", ".join(
                [
                    f"{receiver[1]}({receiver[0]})"
                    for receiver in receivers
                ]
            )

            success, msg = self.mail_service.ensure_login(
                user_id,
                password
            )

            if not success:
                self.db.insert_history(
                    sender=sender_text,
                    receiver=receiver_text,
                    result="Failed",
                    detail=str(msg),
                    file_date=file_date
                )

                self.load_history()

                QMessageBox.critical(
                    self,
                    "Login Failed",
                    str(msg)
                )
                return

            success, msg = self.mail_service.send_mail(
                receivers,
                subject=email_data["subject"],
                html=email_data["html"],
                text=email_data["text"]
            )

            if success:
                self.db.insert_history(
                    sender=sender_text,
                    receiver=receiver_text,
                    result="Success",
                    detail=email_data["html"],
                    file_date=file_date
                )

                self.load_history()

                QMessageBox.information(
                    self,
                    "Success",
                    "Alarm mail sent successfully."
                )

            else:
                self.db.insert_history(
                    sender=sender_text,
                    receiver=receiver_text,
                    result="Failed",
                    detail=str(msg),
                    file_date=file_date
                )

                self.load_history()

                QMessageBox.critical(
                    self,
                    "Error",
                    str(msg)
                )

        except Exception:
            import traceback

            error_detail = traceback.format_exc()
            print(error_detail)

            try:
                self.db.insert_history(
                    sender=sender_text,
                    receiver=receiver_text,
                    result="Failed",
                    detail=error_detail,
                    file_date=file_date
                )

                self.load_history()

            except Exception:
                pass

            QMessageBox.critical(
                self,
                "Send Mail Error",
                error_detail
            )

    def load_history(self):

        rows = self.db.get_history()

        self.history_table.setRowCount(0)

        for row_idx, row in enumerate(rows):

            self.history_table.insertRow(row_idx)

            for col_idx, value in enumerate(row):

                display_value = value

                # Cột Detail
                if col_idx == 5:
                    if row[4] == "Success":
                        display_value = "Click to view"

                item = QTableWidgetItem(str(display_value or ""))

                # Lưu detail thật vào UserRole
                if col_idx == 5:
                    item.setData(
                        Qt.UserRole,
                        value
                    )

                self.history_table.setItem(
                    row_idx,
                    col_idx,
                    item
                )

    # def show_history_detail(self, row, column):
    #     date_value = self.history_table.item(row, 1).text()
    #     time_value = self.history_table.item(row, 2).text()
    #     sender = self.history_table.item(row, 3).text()
    #     receiver = self.history_table.item(row, 4).text()
    #     result = self.history_table.item(row, 5).text()
    #
    #     detail_item = self.history_table.item(row, 6)
    #
    #     detail = detail_item.data(Qt.UserRole)
    #
    #     if detail is None:
    #         detail = detail_item.text()
    #
    #     dialog = QDialog(self)
    #     dialog.setWindowTitle("Mail History Detail")
    #     dialog.resize(900, 650)
    #
    #     layout = QVBoxLayout(dialog)
    #
    #     # ==========================
    #     # MAIL INFORMATION
    #     # ==========================
    #     info_widget = QWidget()
    #
    #     info_layout = QFormLayout(info_widget)
    #     info_layout.setLabelAlignment(Qt.AlignRight)
    #     info_layout.setFormAlignment(Qt.AlignTop)
    #     info_layout.setHorizontalSpacing(20)
    #     info_layout.setVerticalSpacing(10)
    #
    #     font = QFont("Segoe UI", 11)
    #
    #     def create_value(text):
    #         lbl = QLabel(str(text))
    #         lbl.setFont(font)
    #         lbl.setTextInteractionFlags(Qt.TextSelectableByMouse)
    #         return lbl
    #
    #     lbl_date = QLabel("Date")
    #     lbl_time = QLabel("Time")
    #     lbl_sender = QLabel("Sender")
    #     lbl_receiver = QLabel("Receiver")
    #     lbl_result = QLabel("Result")
    #
    #     for lbl in [
    #         lbl_date,
    #         lbl_time,
    #         lbl_sender,
    #         lbl_receiver,
    #         lbl_result
    #     ]:
    #         lbl.setFont(QFont("Segoe UI", 11, QFont.Bold))
    #
    #     info_layout.addRow(lbl_date, create_value(date_value))
    #     info_layout.addRow(lbl_time, create_value(time_value))
    #     info_layout.addRow(lbl_sender, create_value(sender))
    #     info_layout.addRow(lbl_receiver, create_value(receiver))
    #     info_layout.addRow(lbl_result, create_value(result))
    #
    #     layout.addWidget(info_widget)
    #
    #     layout.addWidget(info_widget)
    #
    #     preview = QTextBrowser()
    #     preview.setHtml(detail)
    #     layout.addWidget(preview)
    #
    #     btn_close = QPushButton("Close")
    #     btn_close.clicked.connect(dialog.close)
    #
    #     btn_layout = QHBoxLayout()
    #     btn_layout.addStretch()
    #     btn_layout.addWidget(btn_close)
    #
    #     layout.addLayout(btn_layout)
    #
    #     dialog.exec()
    def show_history_detail(self, row, column):
        date_value = self.history_table.item(row, 1).text()
        time_value = self.history_table.item(row, 2).text()
        sender = self.history_table.item(row, 3).text()
        receiver = self.history_table.item(row, 4).text()
        result = self.history_table.item(row, 5).text()

        detail_item = self.history_table.item(row, 6)
        detail = detail_item.data(Qt.UserRole)

        if detail is None:
            detail = detail_item.text()

        dialog = QDialog(self)
        dialog.setWindowTitle("Mail History")
        dialog.resize(950, 700)

        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(18, 16, 18, 14)
        layout.setSpacing(12)

        title = QLabel("Mail Information")
        title.setFont(QFont("Segoe UI", 13, QFont.Bold))
        layout.addWidget(title)

        info_widget = QWidget()
        info_layout = QFormLayout(info_widget)
        info_layout.setLabelAlignment(Qt.AlignRight)
        info_layout.setFormAlignment(Qt.AlignTop)
        info_layout.setHorizontalSpacing(22)
        info_layout.setVerticalSpacing(8)

        value_font = QFont("Segoe UI", 11)
        label_font = QFont("Segoe UI", 11, QFont.Bold)

        def create_label(text):
            lbl = QLabel(text)
            lbl.setFont(label_font)
            return lbl

        def create_value(text):
            lbl = QLabel(str(text or ""))
            lbl.setFont(value_font)
            lbl.setTextInteractionFlags(Qt.TextSelectableByMouse)
            return lbl

        info_layout.addRow(create_label("Date"), create_value(date_value))
        info_layout.addRow(create_label("Time"), create_value(time_value))
        info_layout.addRow(create_label("Sender"), create_value(sender))
        info_layout.addRow(create_label("Receiver"), create_value(receiver))
        info_layout.addRow(create_label("Result"), create_value(result))

        layout.addWidget(info_widget)

        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setFrameShadow(QFrame.Sunken)
        layout.addWidget(line)

        preview_title = QLabel("Email Content")
        preview_title.setFont(QFont("Segoe UI", 13, QFont.Bold))
        layout.addWidget(preview_title)

        preview = QTextBrowser()
        preview.setHtml(detail)
        layout.addWidget(preview)

        btn_close = QPushButton("Close")
        btn_close.setFixedSize(100, 32)
        btn_close.clicked.connect(dialog.close)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_layout.addWidget(btn_close)

        layout.addLayout(btn_layout)

        dialog.exec()