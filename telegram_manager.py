import logging
import subprocess
import sys
import time
from pathlib import Path

import requests

import config_store


BASE_DIR = Path(__file__).resolve().parent
BOT_SCRIPT = BASE_DIR / "job_apply.py"
LOG_PATH = Path(config_store.CONFIG_PATH).parent / "logs" / "vanmam.log"
LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    filename=str(LOG_PATH),
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


def send_message(token, chat_id, message):
    response = requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data={"chat_id": chat_id, "text": message},
        timeout=15,
    )
    response.raise_for_status()


def start_bot():
    return subprocess.Popen(
        [sys.executable, str(BOT_SCRIPT)],
        cwd=str(BASE_DIR),
    )


def stop_bot(bot_process):
    if bot_process.poll() is None:
        bot_process.terminate()
        try:
            bot_process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            bot_process.kill()
            bot_process.wait()


def main():
    startup_time = int(time.time())
    config = config_store.load_config()
    token = config.get("telegram_token", "")
    chat_id = config.get("chat_id", "")

    if not token or not chat_id:
        logger.info("Telegram is not configured; starting job assistant directly")
        return subprocess.call([sys.executable, str(BOT_SCRIPT)], cwd=str(BASE_DIR))

    bot_process = start_bot()
    send_message(token, chat_id, "Assistant started. Send End or Restart to control it.")
    last_update_id = None

    while True:
        if bot_process.poll() is not None:
            logger.error("Job assistant exited with code %s", bot_process.returncode)
            send_message(token, chat_id, "The job assistant has stopped. Check the local log.")
            return bot_process.returncode

        params = {"timeout": 10}
        if last_update_id is not None:
            params["offset"] = last_update_id + 1

        try:
            response = requests.get(
                f"https://api.telegram.org/bot{token}/getUpdates",
                params=params,
                timeout=15,
            )
            response.raise_for_status()
            updates = response.json().get("result", [])
        except (requests.RequestException, ValueError) as error:
            logger.error("Could not poll Telegram updates: %s", type(error).__name__)
            time.sleep(5)
            continue

        for update in updates:
            last_update_id = update["update_id"]
            message = update.get("message", {})
            if message.get("date", 0) < startup_time:
                continue
            if str(message.get("chat", {}).get("id", "")) != str(chat_id):
                continue

            command = message.get("text", "").strip().lower()
            if command == "end":
                send_message(token, chat_id, "Stopping the job assistant.")
                stop_bot(bot_process)
                return 0
            if command == "restart":
                send_message(token, chat_id, "Restarting the job assistant.")
                stop_bot(bot_process)
                bot_process = start_bot()


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:
        logger.error("Telegram manager stopped unexpectedly: %s", type(error).__name__)
        sys.exit(1)
