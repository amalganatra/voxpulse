import os
import time
from datetime import datetime
from zoneinfo import ZoneInfo

from core.config import Config
from core.data_source import get_active_alerts
from core.journal import is_already_announced, record_alert
from alerts.alexa import send_alexa_speech, send_alexa_notification
from alerts.telegram import send_telegram_message, check_telegram_commands
from tools.diagnostics import run_diagnostics

def is_within_quiet_hours() -> bool:
    """
    Checks if current local time falls within configured quiet hours (e.g. 10 PM - 7 AM).
    """
    try:
        tz = ZoneInfo(Config.TIMEZONE)
        current_hour = datetime.now(tz).hour
    except Exception:
        current_hour = datetime.utcnow().hour

    start = Config.QUIET_HOURS_START
    end = Config.QUIET_HOURS_END

    if start > end:
        # Crosses midnight (e.g., 22:00 to 07:00)
        return current_hour >= start or current_hour < end
    else:
        return start <= current_hour < end

def main():
    print("--- Starting Serverless Alert Engine ---")
    Config.validate()

    # 1. Check interactive Telegram commands
    commands = check_telegram_commands()
    is_muted = commands.get("is_muted", False)
    if is_muted:
        print("[MUTE ACTIVE] Alexa voice announcements are muted via Telegram /stop.")

    if commands.get("requested_test"):
        print("[COMMAND] Telegram /test command received. Running diagnostics...")
        run_diagnostics()

    # 2. Time-gating: Allow voice alerts unless in quiet hours or muted
    # Manual workflow runs automatically bypass quiet hours for easy testing
    is_manual_run = (os.getenv("GITHUB_EVENT_NAME") == "workflow_dispatch" or os.getenv("FORCE_ALEXA", "").lower() == "true")
    quiet = is_within_quiet_hours()
    can_speak = (not is_muted) and (not quiet or is_manual_run)

    if quiet and not is_manual_run:
        print("[QUIET HOURS] Currently in quiet hours. Voice announcements suppressed.")

    # 3. Fetch alerts from data provider
    alerts = get_active_alerts()
    if not alerts:
        print("[INFO] No active alerts returned by data provider.")
        return

    announced_count = 0

    # 4. Process each alert
    for alert in alerts:
        alert_id = alert.get("id")
        title = alert.get("title", "New Alert")
        summary = alert.get("summary", "")
        speech = alert.get("speech", summary)
        url = alert.get("url", "")

        # Prevent duplicate alerts
        if is_already_announced(alert_id):
            print(f"[SKIP] Alert '{alert_id}' was already announced previously.")
            continue

        print(f"[PROCESSING] Dispatching alert: '{title}' ({alert_id})")

        # Format Telegram card
        link_html = f"\n🔗 <a href='{url}'>View Details</a>" if url else ""
        tg_message = f"🚨 <b>{title}</b>\n\n{summary}{link_html}"
        send_telegram_message(tg_message)

        # Dispatch Alexa announcements
        if can_speak:
            print(f"[ALEXA] Speaking: {speech}")
            send_alexa_speech(speech)
            send_alexa_notification(summary)
            announced_count += 1
            time.sleep(3)

        # Record in persistent journal
        record_alert(alert)

    print(f"--- Pipeline Finished. Made {announced_count} hardware announcements. ---")

if __name__ == "__main__":
    main()
