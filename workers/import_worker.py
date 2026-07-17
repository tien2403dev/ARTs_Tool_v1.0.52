####SU DUNG NHAP TRUC TIEP FILE LOG TU FOLDER VÀO
from PyQt5.QtCore import (
    QThread,
    pyqtSignal
)

from services.import_service import (
    load_log_date
)

from services.sqlite_service import (
    SQLiteService
)


class ImportWorker(QThread):

    progress = pyqtSignal(int)

    finished = pyqtSignal()

    error = pyqtSignal(str)

    def __init__(
            self,
            root_folder,
            selected_date
    ):
        super().__init__()
        self.root_folder = root_folder
        self.selected_date = selected_date

    def run(self):

        try:

            df = load_log_date(
                self.root_folder,
                self.selected_date,
                self.progress.emit
            )

            db = SQLiteService()

            skipped_dates = db.insert_dataframe(df)

            db.conn.execute("ANALYZE")
            db.conn.commit()

            if skipped_dates:
                self.error.emit(
                    "Skipped existing File Date(s):\n\n"
                    + "\n".join(skipped_dates)
                )
            db.clear_cache()

            self.finished.emit()

        except Exception as e:

            self.error.emit(
                str(e)
            )