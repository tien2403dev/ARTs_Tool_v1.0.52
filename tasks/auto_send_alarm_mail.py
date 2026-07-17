import sys
import traceback
from pathlib import Path
from datetime import datetime
from services.app_paths import LOG_DIR

def get_app_dir():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent

    return Path(__file__).resolve().parent.parent


PROJECT_ROOT = get_app_dir()

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from services.mail_database import MailDatabase
from services.mail_service import MailService


def write_log(message):
    # log_dir = PROJECT_ROOT / "logs"
    log_dir = LOG_DIR
    log_dir.mkdir(exist_ok=True)

    log_file = log_dir / "auto_send_alarm_mail.log"

    with open(log_file, "a", encoding="utf-8") as f:
        f.write(
            f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}\n"
        )


def main():
    # db = MailDatabase(
    #     db_path=str(PROJECT_ROOT / "database" / "app.db")
    # )
    db = MailDatabase()

    mail_service = MailService()

    sender_text = ""
    receiver_text = ""
    file_date = db.get_yesterday_file_date()

    try:
        write_log("=" * 80)
        write_log(f"Start auto send alarm mail. File date: {file_date}")

        scheduler = db.get_scheduler()

        if not scheduler:
            write_log("Skip: Scheduler config not found.")
            return

        enable_auto_mail, send_time = scheduler

        if int(enable_auto_mail or 0) != 1:
            write_log("Skip: Auto mail is disabled.")
            return

        if not send_time:
            write_log("Skip: Send time is empty.")
            return

        now_time = datetime.now().strftime("%H:%M")

        if now_time < send_time:
            write_log(
                f"Skip: Current time {now_time}, scheduled time {send_time}."
            )
            return

        if db.is_alarm_mail_sent(file_date):
            write_log(
                f"Skip: Alarm mail for {file_date} already sent."
            )
            return

        sender = db.get_enable_sender()

        if not sender:
            write_log("Failed: No enabled sender.")

            db.insert_history(
                sender="",
                receiver="",
                result="Failed",
                detail="No enabled sender.",
                file_date=file_date
            )
            return

        user_id, name, password = sender
        sender_text = f"{name}({user_id})"

        receivers = db.get_enable_receivers()

        if not receivers:
            write_log("Failed: No enabled receivers.")

            db.insert_history(
                sender=sender_text,
                receiver="",
                result="Failed",
                detail="No enabled receivers.",
                file_date=file_date
            )
            return

        receiver_text = ", ".join(
            [
                f"{receiver[1]}({receiver[0]})"
                for receiver in receivers
            ]
        )

        email_data = db.build_alarm_email_for_send(file_date)

        if not email_data:
            write_log(
                f"No data: No slot fail from 3 consecutive times for {file_date}."
            )
            return

        success, msg = mail_service.ensure_login(
            user_id,
            password
        )

        if not success:
            write_log(f"Login failed: {msg}")

            db.insert_history(
                sender=sender_text,
                receiver=receiver_text,
                result="Failed",
                detail=str(msg),
                file_date=file_date
            )
            return

        success, msg = mail_service.send_mail(
            receivers,
            subject=email_data["subject"],
            html=email_data["html"],
            text=email_data["text"]
        )

        if success:
            write_log("Success: Alarm mail sent successfully.")

            db.insert_history(
                sender=sender_text,
                receiver=receiver_text,
                result="Success",
                detail=email_data["html"],
                file_date=file_date
            )
            return

        write_log(f"Send failed: {msg}")

        db.insert_history(
            sender=sender_text,
            receiver=receiver_text,
            result="Failed",
            detail=str(msg),
            file_date=file_date
        )

    except Exception:
        error_detail = traceback.format_exc()
        write_log(error_detail)

        try:
            db.insert_history(
                sender=sender_text,
                receiver=receiver_text,
                result="Failed",
                detail=error_detail,
                file_date=file_date
            )
        except Exception:
            pass


if __name__ == "__main__":
    main()