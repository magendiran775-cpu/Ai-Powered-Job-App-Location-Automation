import logging
import subprocess
import sys
import webbrowser
from pathlib import Path
from threading import Timer

from flask import Flask, render_template, request

import config_store
from resume_reader import read_resume


BASE_DIR = Path(__file__).resolve().parent
BOT_SCRIPT = BASE_DIR / "telegram_manager.py"
LOG_PATH = (
    Path(config_store.CONFIG_PATH).parent
    / "logs"
    / "vanmam.log"
)

LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    filename=str(LOG_PATH),
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
bot_process = None


def open_browser():
    webbrowser.open_new("http://127.0.0.1:5000")


@app.route("/")
def form():
    return render_template("form.html", config=config_store.load_config())


@app.route("/submit", methods=["POST"])
def submit_data():
    global bot_process

    if bot_process is not None and bot_process.poll() is None:
        return "The assistant is already running. Stop it before changing settings.", 409

    config = {
        "user_id": request.form.get("user_id", "").strip(),
        "password": request.form.get("password", "").strip(),
        "roles": request.form.get("roles", "").strip(),
        "resume_path": request.form.get("resume_path", "").strip(),
        "years": request.form.get("years", "").strip(),
        "months": request.form.get("months", "").strip(),
        "links": request.form.get("links", "").strip(),
        "api_key": request.form.get("api_key", "").strip(),
        "ai_consent": request.form.get("ai_consent") == "on",
        "telegram_token": request.form.get("telegram_token", "").strip(),
        "chat_id": request.form.get("chat_id", "").strip(),
    }

    if not config["user_id"] or not config["password"] or not config["roles"]:
        return "LinkedIn username, password, and target roles are required.", 400
    if bool(config["telegram_token"]) != bool(config["chat_id"]):
        return "Enter both Telegram fields or leave both blank.", 400
    if config["ai_consent"] and (not config["api_key"] or not config["resume_path"]):
        return "AI matching needs a Gemini API key and a resume path.", 400
    if config["ai_consent"]:
        try:
            read_resume(config["resume_path"])
        except (OSError, ValueError) as error:
            return f"Resume could not be read: {error}", 400

    try:
        config_store.save_config(config)
        bot_process = subprocess.Popen(
            [sys.executable, str(BOT_SCRIPT)],
            cwd=str(BASE_DIR),
        )
    except Exception:
        logger.exception("Could not save configuration or start the job assistant")
        return (
            "Could not save the settings or start the assistant. "
            f"Check the log at {LOG_PATH}.",
            500,
        )

    return render_template("started.html", log_path=LOG_PATH)


if __name__ == "__main__":
    Timer(1, open_browser).start()
    app.run(host="127.0.0.1", debug=False, use_reloader=False)
