import sqlite3
import os
from datetime import datetime, timedelta
from html import escape
from services.app_paths import DB_PATH
class MailDatabase:

    def __init__(self, db_path=None):
        self.db_path = str(db_path or DB_PATH)
        self.init_db()
        self.init_table()
    def connect(self):
        return sqlite3.connect(self.db_path)
    # ================= INIT =================
    def init_db(self):
        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS sender (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT,
            name TEXT,
            password TEXT,
            is_enable INTEGER DEFAULT 0,
            last_login TEXT
        )
        """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS mail_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_date TEXT,
            time TEXT,
            sender TEXT,
            receiver TEXT,
            result TEXT,
            detail TEXT
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS receiver (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            emp_id TEXT,
            name TEXT,
            department TEXT,
            is_enable INTEGER DEFAULT 0
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS scheduler (
            id INTEGER PRIMARY KEY,
            enable_auto_mail INTEGER DEFAULT 0,
            send_time TEXT
        )
        """)

        # ensure scheduler row exists
        cursor.execute("SELECT COUNT(*) FROM scheduler")

        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                                INSERT INTO scheduler(id, enable_auto_mail, send_time)
                                VALUES (1, 0, '09:00')
                                """)

        conn.commit()
        conn.close()

    # ================= HISTORY =================
    # def insert_history(self, sender, receiver, result, detail=""):
    #
    #     conn = self.connect()
    #     cursor = conn.cursor()
    #
    #     cursor.execute("""
    #         INSERT INTO mail_history(time, sender, receiver, result, detail)
    #         VALUES (?, ?, ?, ?, ?)
    #     """, (
    #         datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    #         sender,
    #         receiver,
    #         result,
    #         detail
    #     ))
    #
    #     conn.commit()
    #     conn.close()
    def insert_history(self, sender, receiver, result, detail="", file_date=""):

        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO mail_history(
                file_date,
                time,
                sender,
                receiver,
                result,
                detail
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            file_date,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            sender,
            receiver,
            result,
            detail
        ))

        conn.commit()
        conn.close()

    def is_alarm_mail_sent(self, file_date):

        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 1
            FROM mail_history
            WHERE file_date = ?
              AND result = 'Success'
            LIMIT 1
        """, (
            file_date,
        ))

        exists = cursor.fetchone() is not None

        conn.close()

        return exists

    # def get_history(self):
    #
    #     conn = self.connect()
    #     cursor = conn.cursor()
    #
    #     cursor.execute("""
    #         SELECT
    #             id,
    #             time,
    #             sender,
    #             receiver,
    #             result,
    #             detail
    #         FROM mail_history
    #         ORDER BY id DESC
    #     """)
    #
    #     rows = cursor.fetchall()
    #
    #     conn.close()
    #
    #     return rows
    def get_history(self):

        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                id,
                file_date,
                time,
                sender,
                receiver,
                result,
                detail
            FROM mail_history
            ORDER BY id DESC
        """)

        rows = cursor.fetchall()
        conn.close()

        return rows

    # ================= SENDER =================
    def get_senders(self):

        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, user_id, name, password, is_enable, last_login
            FROM sender
        """)

        rows = cursor.fetchall()
        conn.close()

        return rows

    def add_sender(self, user_id, name, password, is_enable=0):

        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO sender (user_id, name, password, is_enable)
            VALUES (?, ?, ?, ?)
        """, (user_id, name, password, is_enable))

        conn.commit()
        conn.close()

    def update_sender(self, sender_id, user_id, name, password=None):

        conn = self.connect()
        cursor = conn.cursor()

        if password:
            cursor.execute("""
                UPDATE sender
                SET user_id = ?, name = ?, password = ?
                WHERE id = ?
            """, (user_id, name, password, sender_id))
        else:
            cursor.execute("""
                UPDATE sender
                SET user_id = ?, name = ?
                WHERE id = ?
            """, (user_id, name, sender_id))

        conn.commit()
        conn.close()

    def get_sender_by_id(self, sender_id):

        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, user_id, name, password
            FROM sender
            WHERE id = ?
        """, (sender_id,))

        row = cursor.fetchone()
        conn.close()

        return row

    def delete_sender(self, id):

        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("DELETE FROM sender WHERE id=?", (id,))

        conn.commit()
        conn.close()

    def reset_all_senders(self):

        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE sender
            SET is_enable = 0
        """)

        conn.commit()
        conn.close()

    def update_sender_enable(self, sender_id, value):

        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE sender
            SET is_enable = ?
            WHERE id = ?
        """, (value, sender_id))

        conn.commit()
        conn.close()
    # ================= RECEIVER =================
    def get_receivers(self):

        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, emp_id, name, department, is_enable
            FROM receiver
        """)

        rows = cursor.fetchall()
        conn.close()

        return rows

    def add_receiver(self, emp_id, name, department):

        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO receiver(emp_id, name, department)
            VALUES (?, ?, ?)
        """, (emp_id, name, department))

        conn.commit()
        conn.close()

    def update_receiver(self, receiver_id, emp_id, name, department):

        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE receiver
            SET emp_id=?,
                name=?,
                department=?
            WHERE id = ?
        """, (emp_id, name, department, receiver_id))

        conn.commit()
        conn.close()

    def delete_receiver(self, id):

        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("DELETE FROM receiver WHERE id=?", (id,))

        conn.commit()
        conn.close()

    # ================= SCHEDULER =================
    def get_scheduler(self):

        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT enable_auto_mail, send_time
            FROM scheduler
            WHERE id=1
        """)

        row = cursor.fetchone()
        conn.close()

        return row

    def update_scheduler(self, enable, send_time):

        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE scheduler
            SET enable_auto_mail=?, send_time=?
            WHERE id=1
        """, (enable, send_time))

        conn.commit()
        conn.close()

    def get_receiver_by_id(self, receiver_id):

        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, emp_id, name, department, is_enable
            FROM receiver
            WHERE id = ?
        """, (receiver_id,))

        row = cursor.fetchone()
        conn.close()

        return row

    def reset_all_receivers(self):

        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE receiver
            SET is_enable = 0
        """)

        conn.commit()
        conn.close()

    def update_receiver_enable(self, receiver_id, value):

        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE receiver
            SET is_enable = ?
            WHERE id = ?
        """, (value, receiver_id))

        conn.commit()
        conn.close()

    def get_enable_sender(self):

        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT user_id, name, password
            FROM sender
            WHERE is_enable = 1
            LIMIT 1
        """)

        row = cursor.fetchone()
        conn.close()

        return row

    def get_enable_receivers(self):

        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT emp_id, name
            FROM receiver
            WHERE is_enable = 1
        """)

        rows = cursor.fetchall()
        conn.close()

        return rows

    ####=================TEMPLATE MAIL
    def init_table(self):
        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS email_template (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            template_name TEXT NOT NULL DEFAULT 'DEFAULT',
            subject TEXT NOT NULL,
            heading TEXT,
            closing TEXT,
            is_active INTEGER DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """)

        # =========================
        # INSERT DEFAULT TEMPLATE
        # =========================
        cursor.execute("""
        INSERT INTO email_template (
            template_name,
            subject,
            heading,
            closing
        )
        SELECT
            'DEFAULT',
            'Slot Error Report',
            '',
            ''
        WHERE NOT EXISTS (
            SELECT 1
            FROM email_template
            WHERE template_name = 'DEFAULT'
        )
        """)

        conn.commit()
        conn.close()

    def get_active_template(self):
        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, template_name, subject, heading, closing
            FROM email_template
            WHERE is_active = 1
            ORDER BY id DESC
            LIMIT 1
        """)

        row = cursor.fetchone()
        conn.close()

        if not row:
            return None

        return {
            "id": row[0],
            "template_name": row[1] or "",
            "subject": row[2] or "",
            "heading": row[3] or "",
            "closing": row[4] or ""
        }
    def update_template(self, template_id, subject, heading, closing):
        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE email_template
            SET subject = ?,
                heading = ?,
                closing = ?,
                updated_at = ?
            WHERE id = ?
        """, (
            subject.strip(),
            heading.strip(),
            closing.strip() if closing else "",
            datetime.now(),
            template_id
        ))

        conn.commit()
        conn.close()
    def set_active_template(self, template_id):
        conn = self.connect()
        cursor = conn.cursor()

        # reset all
        cursor.execute("UPDATE email_template SET is_active = 0")

        # set active
        cursor.execute("""
            UPDATE email_template
            SET is_active = 1,
                updated_at = ?
            WHERE id = ?
        """, (datetime.now(), template_id))

        conn.commit()
        conn.close()
    def create_template(self, name, subject, heading, closing=""):
        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO email_template (
                template_name,
                subject,
                heading,
                closing,
                is_active,
                created_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, 1, ?, ?)
        """, (
            name,
            subject.strip(),
            heading.strip(),
            closing.strip() if closing else "",
            datetime.now(),
            datetime.now()
        ))

        conn.commit()
        conn.close()

    def render_email(self, template, body_html):
        heading = template.get("heading") or ""
        closing = template.get("closing") or ""

        heading_html = ""
        if heading.strip():
            heading_html = f"""
            <div style="margin-bottom: 16px;">
                {heading}
            </div>
            """

        closing_html = ""
        if closing.strip():
            closing_html = f"""
            <div style="margin-top: 18px;">
                {closing}
            </div>
            """

        return f"""
        <html>
            <body style="font-family: Arial, sans-serif; font-size: 13px;">
                {heading_html}
                {body_html or ""}
                {closing_html}
            </body>
        </html>
        """
    def get_yesterday_file_date(self):
        return (
            datetime.now() - timedelta(days=1)
        ).strftime("%Y%m%d")

    def format_file_date(self, file_date):
        try:
            return datetime.strptime(
                file_date,
                "%Y%m%d"
            ).strftime("%d/%m/%Y")
        except Exception:
            return file_date

    def get_alarm_slots_for_mail(self, file_date=None):
        if file_date is None:
            file_date = self.get_yesterday_file_date()

        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                DATE,
                EQP,
                HANDLER,
                ZONE,
                SLOT,
                START_TIME,
                END_TIME,
                COUNT_FAIL
            FROM alarm_summary
            WHERE DATE = ?
              AND COUNT_FAIL >= 3
            ORDER BY EQP, HANDLER, ZONE, SLOT, START_TIME
        """, (file_date,))

        rows = cursor.fetchall()
        conn.close()

        return rows

    def get_fail_history_for_mail(
            self,
            file_date,
            eqp,
            handler,
            zone,
            slot
    ):
        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                Datetime,
                Model,
                LOTID,
                SCRAP,
                Fail
            FROM fail_history
            WHERE File_Date = ?
              AND EQP = ?
              AND Handler = ?
              AND ZONE = ?
              AND SLOT = ?
            ORDER BY Datetime
        """, (
            file_date,
            eqp,
            handler,
            zone,
            slot
        ))

        rows = cursor.fetchall()
        conn.close()

        return rows

    def build_alarm_body_html(self, file_date=None):
        if file_date is None:
            file_date = self.get_yesterday_file_date()

        alarm_slots = self.get_alarm_slots_for_mail(file_date)

        if not alarm_slots:
            return None

        display_date = self.format_file_date(file_date)

        html = f"""
        <div style="font-family: Arial, sans-serif; font-size: 13px;">
            <p style="font-weight: bold; font-size: 15px;">
                Danh sách slot phát sinh lỗi từ 3 lần trở lên trong ngày: {escape(display_date)}
            </p>
        """

        for row in alarm_slots:
            (
                date,
                eqp,
                handler,
                zone,
                slot,
                start_time,
                end_time,
                count_fail
            ) = row

            history_rows = self.get_fail_history_for_mail(
                file_date=date,
                eqp=eqp,
                handler=handler,
                zone=zone,
                slot=slot
            )

            html += f"""
            <div style="margin-top: 18px;">
                <p style="font-weight: bold; margin-bottom: 6px;">
                    EQP: {escape(str(eqp))}
                    &nbsp; & &nbsp;
                    Handler: {escape(str(handler))}
                    &nbsp; & &nbsp;
                    Zone: {escape(str(zone))}
                    &nbsp; & &nbsp;
                    Slot: {escape(str(slot))}
                </p>

                <table style="
                    border-collapse: collapse;
                    width: 100%;
                    font-family: Arial, sans-serif;
                    font-size: 12px;
                ">
                    <thead>
                        <tr style="background-color: #0d6efd; color: white;">
                            <th style="border: 1px solid #cccccc; padding: 6px;">Date time</th>
                            <th style="border: 1px solid #cccccc; padding: 6px;">Model</th>
                            <th style="border: 1px solid #cccccc; padding: 6px;">Lot ID</th>
                            <th style="border: 1px solid #cccccc; padding: 6px;">Scrap code</th>
                            <th style="border: 1px solid #cccccc; padding: 6px;">Fail qty</th>
                        </tr>
                    </thead>
                    <tbody>
            """

            for item in history_rows:
                datetime_value, model, lotid, scrap, fail = item

                html += f"""
                        <tr>
                            <td style="border: 1px solid #cccccc; padding: 6px;">
                                {escape(str(datetime_value or ""))}
                            </td>
                            <td style="border: 1px solid #cccccc; padding: 6px;">
                                {escape(str(model or ""))}
                            </td>
                            <td style="border: 1px solid #cccccc; padding: 6px;">
                                {escape(str(lotid or ""))}
                            </td>
                            <td style="border: 1px solid #cccccc; padding: 6px;">
                                {escape(str(scrap or ""))}
                            </td>
                            <td style="border: 1px solid #cccccc; padding: 6px; text-align: center;">
                                {escape(str(fail or ""))}
                            </td>
                        </tr>
                """

            html += """
                    </tbody>
                </table>
            </div>
            """

        html += """
        </div>
        """

        return html

    def build_alarm_email_for_preview(self, file_date=None):
        template = self.get_active_template()

        if not template:
            return None

        body_html = self.build_alarm_body_html(file_date)

        if not body_html:
            return None

        return {
            "subject": template["subject"],
            "heading": template["heading"],
            "closing": template["closing"],
            "html": body_html
        }

    def build_alarm_email_for_send(self, file_date=None):
        template = self.get_active_template()

        if not template:
            return None

        body_html = self.build_alarm_body_html(file_date)

        if not body_html:
            return None

        html = self.render_email(
            template,
            body_html
        )

        return {
            "subject": template.get("subject") or "Slot Error Report",
            "html": html,
            "text": template.get("heading") or "Slot Error Report"
        }