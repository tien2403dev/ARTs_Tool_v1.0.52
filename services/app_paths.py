import os
import sys
from pathlib import Path


def get_app_dir():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent

    return Path(__file__).resolve().parent.parent

def get_server_root():
    env = os.environ.get("ARTS_SERVER_ROOT")

    if env:
        return Path(env)

    app_dir = get_app_dir()

    if app_dir.name.lower() == "package":
        return app_dir.parent

    return app_dir


def get_db_path():
    env_db = os.environ.get("ARTS_DB_PATH")

    if env_db:
        return Path(env_db)

    return get_server_root() / "database" / "app.db"


def get_log_dir():
    return get_server_root() / "logs"


APP_DIR = get_app_dir()
SERVER_ROOT = get_server_root()

DB_PATH = get_db_path()
DB_DIR = DB_PATH.parent

LOG_DIR = get_log_dir()

