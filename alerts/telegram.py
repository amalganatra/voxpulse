import requests
from core.config import Config

def send_telegram_message(message: str) -> bool:
    """
    Sends an HTML-formatted message to the configured Telegram chat.
    """
    if not Config.TELEGRAM_BOT_TOKEN or not Config.TELEGRAM_CHAT_ID:
        safe_msg = message.encode('ascii', 'replace').decode('ascii')
        print(f"[INFO] Telegram credentials missing. Logging message locally:\n{safe_msg}")
        return False

    url = f"https://api.telegram.org/bot{Config.TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": Config.TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "HTML",
        "disable_web_page_preview": False
    }

    try:
        res = requests.post(url, json=payload, timeout=15)
        res.raise_for_status()
        return True
    except Exception as e:
        print(f"[ERROR] Failed to send Telegram message: {e}")
        return False

def send_telegram_document(file_path: str, caption: str = "") -> bool:
    """
    Uploads a document (PDF, CSV, JSON, etc.) to Telegram.
    """
    if not Config.TELEGRAM_BOT_TOKEN or not Config.TELEGRAM_CHAT_ID:
        return False

    url = f"https://api.telegram.org/bot{Config.TELEGRAM_BOT_TOKEN}/sendDocument"
    try:
        with open(file_path, "rb") as f:
            files = {"document": f}
            data = {"chat_id": Config.TELEGRAM_CHAT_ID, "caption": caption}
            res = requests.post(url, data=data, files=files, timeout=30)
            res.raise_for_status()
            return True
    except Exception as e:
        print(f"[ERROR] Failed to send Telegram document: {e}")
        return False

def check_telegram_commands() -> dict:
    """
    Reads recent messages in the Telegram chat and checks for slash commands:
    - /stop or /mute   -> Mutes Alexa voice output
    - /start or /resume -> Unmutes Alexa voice output
    - /test or /testalexa -> Requests immediate hardware diagnostic test
    """
    status = {
        "is_muted": False,
        "requested_test": False
    }

    if not Config.TELEGRAM_BOT_TOKEN or not Config.TELEGRAM_CHAT_ID:
        return status

    url = f"https://api.telegram.org/bot{Config.TELEGRAM_BOT_TOKEN}/getUpdates"
    try:
        res = requests.get(url, timeout=10)
        if res.status_code != 200:
            return status

        data = res.json()
        if not data.get("ok"):
            return status

        # Parse backwards to get the most recent commands
        for update in reversed(data.get("result", [])):
            message = update.get("message", {})
            text = message.get("text", "").lower().strip()
            chat_id = str(message.get("chat", {}).get("id", ""))

            if chat_id == str(Config.TELEGRAM_CHAT_ID):
                if text in ["/test", "/testalexa"]:
                    status["requested_test"] = True
                elif text in ["/stop", "/mute"] and not status.get("mute_processed"):
                    status["is_muted"] = True
                    status["mute_processed"] = True
                elif text in ["/start", "/resume"] and not status.get("mute_processed"):
                    status["is_muted"] = False
                    status["mute_processed"] = True

    except Exception as e:
        print(f"[WARNING] Could not check Telegram updates: {e}")

    return status
