import sys
import traceback
from pathlib import Path
from datetime import datetime


def get_app_dir():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent

    return Path(__file__).resolve().parent.parent


PROJECT_ROOT = get_app_dir()

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from services.app_paths import LOG_DIR
from services.auto_import_service import AutoImportService


def write_log(message):
    LOG_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    log_file = LOG_DIR / "auto_import_log.log"

    with open(
        log_file,
        "a",
        encoding="utf-8"
    ) as f:
        f.write(
            f"[{datetime.now():%Y-%m-%d %H:%M:%S}] "
            f"{message}\n"
        )


def main():
    write_log("=" * 80)
    write_log("START: Auto import task started.")

    try:
        success, message = (
            AutoImportService().import_yesterday()
        )

        if success:
            write_log(f"SUCCESS: {message}")
        else:
            write_log(f"SKIP: {message}")

    except Exception as exc:
        write_log(f"ERROR: {exc}")
        write_log(traceback.format_exc())

    finally:
        write_log("END: Auto import task finished.")


if __name__ == "__main__":
    main()