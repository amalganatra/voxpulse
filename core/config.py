import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """
    Central configuration and credentials validator.
    Loads secrets securely from environment variables or GitHub Actions Secrets.
    """
    # Telegram
    TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
    TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

    # Alexa - Voice Monkey v3 (Spoken Audio TTS & Routine Triggers)
    VOICEMONKEY_TOKEN = os.getenv("VOICEMONKEY_TOKEN")
    VOICEMONKEY_DEVICE = os.getenv("VOICEMONKEY_DEVICE", "alerts")

    # Alexa - Notify Me (Yellow Notification Light & Chimes)
    NOTIFY_ME_ACCESS_CODE = os.getenv("NOTIFY_ME_ACCESS_CODE")

    # Operational Settings
    TIMEZONE = os.getenv("TIMEZONE", "UTC")
    QUIET_HOURS_START = int(os.getenv("QUIET_HOURS_START", "22"))  # 10:00 PM
    QUIET_HOURS_END = int(os.getenv("QUIET_HOURS_END", "7"))       # 7:00 AM

    @classmethod
    def validate(cls):
        """
        Validates presence of core credentials and prints friendly warnings for optional ones.
        """
        missing_critical = []
        if not cls.TELEGRAM_BOT_TOKEN or not cls.TELEGRAM_CHAT_ID:
            missing_critical.append("Telegram (TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID)")

        if missing_critical:
            print(f"[WARNING] Missing configuration: {', '.join(missing_critical)}. Some alerts may be disabled.")

        if not cls.VOICEMONKEY_TOKEN:
            print("[INFO] VOICEMONKEY_TOKEN not configured. Spoken voice announcements will be skipped.")
            
        if not cls.NOTIFY_ME_ACCESS_CODE:
            print("[INFO] NOTIFY_ME_ACCESS_CODE not configured. Alexa yellow ring notifications will be skipped.")
