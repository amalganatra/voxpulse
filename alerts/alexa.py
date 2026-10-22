import requests
from core.config import Config

def get_voicemonkey_devices() -> list:
    """
    Queries Voice Monkey v3 to list all registered devices (Speakers & Routine Triggers).
    """
    if not Config.VOICEMONKEY_TOKEN:
        return []

    url = "https://api-v3.voicemonkey.io/devices"
    try:
        response = requests.get(url, params={"token": Config.VOICEMONKEY_TOKEN}, timeout=10)
        if response.status_code == 200:
            return response.json().get("data", [])
        return []
    except Exception as e:
        print(f"[ERROR] Could not fetch Voice Monkey devices: {e}")
        return []

def resolve_device_target() -> tuple:
    """
    Resolves the exact device ID and capability ('speakers', 'routines', or 'unknown').
    Matches against Config.VOICEMONKEY_DEVICE or auto-targets if only one is registered.
    """
    target = Config.VOICEMONKEY_DEVICE or "alerts"
    devices = get_voicemonkey_devices()
    if not devices:
        return target, "unknown"

    # Match by ID or Name
    for d in devices:
        if d.get("id", "").lower() == target.lower() or d.get("name", "").lower() == target.lower():
            return d.get("id"), d.get("capability", "unknown")

    # If only 1 speaker exists, automatically target it
    speakers = [d for d in devices if d.get("capability") == "speakers"]
    if len(speakers) == 1:
        return speakers[0].get("id"), "speakers"

    # If only 1 routine trigger exists, target it
    routines = [d for d in devices if d.get("capability") == "routines"]
    if len(routines) == 1:
        return routines[0].get("id"), "routines"

    return target, "unknown"

def send_alexa_speech(speech_text: str) -> bool:
    """
    Speaks an announcement out loud on Alexa hardware via Voice Monkey v3.
    Automatically handles Speaker devices (/announce) and Routine Triggers (/trigger).
    """
    if not Config.VOICEMONKEY_TOKEN:
        return False

    device_id, capability = resolve_device_target()
    print(f"[ALEXA] Targeting Voice Monkey device '{device_id}' (capability: {capability})")

    # 1. Routine Trigger path
    if capability == "routines":
        url = "https://api-v3.voicemonkey.io/trigger"
        payload = {
            "token": Config.VOICEMONKEY_TOKEN,
            "device": device_id,
            "var-ALERT_TEXT": speech_text
        }
        try:
            res = requests.post(url, json=payload, timeout=15)
            if res.status_code == 200:
                print(f"[SUCCESS] Voice Monkey Routine triggered on '{device_id}'.")
                return True
        except Exception as e:
            print(f"[ERROR] Failed to trigger Voice Monkey routine: {e}")
        return False

    # 2. Speaker path (direct Text-to-Speech)
    url = "https://api-v3.voicemonkey.io/announce"
    payload = {
        "token": Config.VOICEMONKEY_TOKEN,
        "device": device_id,
        "speech": speech_text
    }

    try:
        res = requests.post(url, json=payload, timeout=15)
        if res.status_code == 200:
            print(f"[SUCCESS] Alexa spoke announcement on '{device_id}'.")
            return True
        else:
            # Fallback to GET
            res = requests.get(url, params=payload, timeout=15)
            if res.status_code == 200:
                return True
            print(f"[ERROR] Voice Monkey announcement error: {res.status_code} - {res.text}")
    except Exception as e:
        print(f"[ERROR] Failed to connect to Voice Monkey /announce: {e}")

    return False

def send_alexa_notification(notification_text: str) -> bool:
    """
    Lights up the yellow notification ring and plays an Alexa chime via Notify Me API.
    """
    if not Config.NOTIFY_ME_ACCESS_CODE:
        return False

    url = "https://api.notifymyecho.com/v1/NotifyMe"
    payload = {
        "notification": notification_text,
        "accessCode": Config.NOTIFY_ME_ACCESS_CODE
    }

    try:
        res = requests.post(url, json=payload, timeout=15)
        if res.status_code in (200, 201, 202):
            print("[SUCCESS] Alexa Notify Me yellow notification ring activated.")
            return True
        print(f"[ERROR] Notify Me API error: {res.status_code} - {res.text}")
    except Exception as e:
        print(f"[ERROR] Failed to connect to Notify Me: {e}")

    return False
