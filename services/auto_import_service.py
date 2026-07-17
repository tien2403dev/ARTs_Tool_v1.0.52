import sqlite3
from pathlib import Path
from datetime import datetime, timedelta

from services.app_paths import DB_PATH
from services.import_service import get_txt_files_by_date, load_log_date
from services.sqlite_service import SQLiteService


class AutoImportService:
    def __init__(self, db_path=None):
        self.db_path = str(db_path or DB_PATH)
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_table()

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def _init_table(self):
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS auto_import_scheduler (
                    id INTEGER PRIMARY KEY,
                    enable_auto_import INTEGER DEFAULT 0,
                    import_time TEXT DEFAULT '00:00',
                    log_folder TEXT DEFAULT '',
                    last_import_date TEXT DEFAULT ''
                )
            """)
            conn.execute("""
                INSERT OR IGNORE INTO auto_import_scheduler(
                    id, enable_auto_import, import_time, log_folder, last_import_date
                ) VALUES (1, 0, '00:00', '', '')
            """)

    def get_config(self):
        with self._connect() as conn:
            return conn.execute("""
                SELECT enable_auto_import, import_time, log_folder, last_import_date
                FROM auto_import_scheduler
                WHERE id = 1
            """).fetchone()

    def save_config(self, enable, import_time, log_folder):
        with self._connect() as conn:
            conn.execute("""
                UPDATE auto_import_scheduler
                SET enable_auto_import = ?, import_time = ?, log_folder = ?
                WHERE id = 1
            """, (int(bool(enable)), import_time, log_folder.strip()))

    def set_last_import_date(self, file_date):
        with self._connect() as conn:
            conn.execute("""
                UPDATE auto_import_scheduler
                SET last_import_date = ?
                WHERE id = 1
            """, (file_date,))

    def import_yesterday(self):
        config = self.get_config()

        if not config:
            return False, "Auto import configuration not found."

        enable, import_time, log_folder, last_import_date = config

        if int(enable or 0) != 1:
            return False, "Auto import is disabled."

        now = datetime.now()

        if now.strftime("%H:%M") < (import_time or "00:00"):
            return False, (
                f"Current time is earlier than "
                f"scheduled time {import_time}."
            )

        target = now - timedelta(days=1)

        selected_date = target.strftime("%Y-%m-%d")
        file_date = target.strftime("%Y%m%d")

        folder = Path(log_folder or "")

        if not log_folder or not folder.is_dir():
            raise FileNotFoundError(
                f"Log folder does not exist: {log_folder}"
            )

        db = SQLiteService()

        try:
            # Chỉ xem là đã import khi ngày đó thực sự
            # còn tồn tại trong database.
            if db.is_file_date_exists(file_date):
                if last_import_date != file_date:
                    self.set_last_import_date(file_date)

                return False, (
                    f"File_Date {file_date} already exists "
                    f"in database."
                )

            # Nếu lịch sử ghi đã import nhưng dữ liệu đã bị xóa,
            # xóa trạng thái cũ để cho phép import lại.
            if last_import_date == file_date:
                self.set_last_import_date("")

            files = get_txt_files_by_date(
                str(folder),
                selected_date
            )

            if not files:
                return False, (
                    f"No log file found for {selected_date}."
                )

            df = load_log_date(
                str(folder),
                selected_date
            )

            if df.empty:
                return False, (
                    f"Log files for {selected_date} "
                    f"contain no SLOT_END data."
                )

            skipped_dates = db.insert_dataframe(df)

            db.conn.execute("ANALYZE")
            db.conn.commit()
            db.clear_cache()

            if skipped_dates:
                return False, (
                        "Skipped existing File_Date: "
                        + ", ".join(skipped_dates)
                )

            self.set_last_import_date(file_date)

            return True, (
                f"Imported {len(df):,} rows "
                f"for {file_date}."
            )

        finally:
            db.conn.close()
