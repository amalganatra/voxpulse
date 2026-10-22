import os
import json
from datetime import datetime

JOURNAL_FILE = "alerts_journal.json"

def load_journal() -> list:
    """
    Loads historical alert records from the JSON ledger.
    """
    if os.path.exists(JOURNAL_FILE):
        try:
            with open(JOURNAL_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"[WARNING] Could not read journal file: {e}")
            return []
    return []

def save_journal(entries: list):
    """
    Saves alert records back to the JSON ledger.
    """
    try:
        with open(JOURNAL_FILE, "w", encoding="utf-8") as f:
            json.dump(entries, f, indent=2)
    except Exception as e:
        print(f"[ERROR] Could not save journal file: {e}")

def is_already_announced(alert_id: str) -> bool:
    """
    Checks if an alert ID has already been announced to prevent spam.
    """
    entries = load_journal()
    return any(e.get("id") == alert_id for e in entries)

def record_alert(alert: dict):
    """
    Records an announced alert into the journal.
    """
    entries = load_journal()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    entry = {
        "id": alert.get("id"),
        "title": alert.get("title"),
        "announced_at": now_str,
        "summary": alert.get("summary")
    }

    # Avoid duplicate ID insertions
    if not any(e.get("id") == alert.get("id") for e in entries):
        entries.append(entry)
        save_journal(entries)
