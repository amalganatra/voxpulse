"""
Alexa & Telegram Integration Diagnostic Tool
=============================================
Run this script locally or via GitHub Actions to test your Voice Monkey,
Notify Me, and Telegram connectivity in isolation.
"""

import sys
import os

# Ensure project root is in python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from core.config import Config
from alerts.alexa import get_voicemonkey_devices, resolve_device_target, send_alexa_speech, send_alexa_notification
from alerts.telegram import send_telegram_message

def run_diagnostics():
    print("==================================================")
    print("   Alexa & Telegram Integration Diagnostics      ")
    print("==================================================\n")

    report = []

    # 1. Test Voice Monkey
    print("[1/3] Testing Voice Monkey v3...")
    devices = get_voicemonkey_devices()
    if devices:
        print(f"[SUCCESS] Discovered {len(devices)} device(s) in Voice Monkey account:")
        for d in devices:
            print(f"  • Name: '{d.get('name')}' | ID: '{d.get('id')}' | Capability: '{d.get('capability')}'")
        
        target_id, capability = resolve_device_target()
        print(f"Targeting device: '{target_id}' ({capability})")
        success = send_alexa_speech("This is a test announcement from your Smart Alert Engine.")
        if success:
            report.append(f"✅ <b>Voice Monkey</b>: Announcement sent to device <code>{target_id}</code>.")
        else:
            report.append(f"❌ <b>Voice Monkey</b>: Failed to trigger device <code>{target_id}</code>.")
    else:
        print("[WARNING] No Voice Monkey devices found or VOICEMONKEY_TOKEN missing.")
        report.append("⚠️ <b>Voice Monkey</b>: No devices found or token missing.")

    # 2. Test Notify Me
    print("\n[2/3] Testing Notify Me (Yellow Notification Ring)...")
    if Config.NOTIFY_ME_ACCESS_CODE:
        nm_success = send_alexa_notification("Test notification from Smart Alert Engine.")
        if nm_success:
            report.append("✅ <b>Notify Me</b>: Yellow ring notification light triggered.")
        else:
            report.append("❌ <b>Notify Me</b>: Failed to send notification.")
    else:
        print("[INFO] NOTIFY_ME_ACCESS_CODE not set.")
        report.append("ℹ️ <b>Notify Me</b>: Not configured (optional).")

    # 3. Test Telegram
    print("\n[3/3] Sending Diagnostic Summary to Telegram...")
    if Config.TELEGRAM_BOT_TOKEN and Config.TELEGRAM_CHAT_ID:
        summary_msg = "🔊 <b>Smart Alert Engine Diagnostic Report</b>\n\n" + "\n".join(report)
        tg_success = send_telegram_message(summary_msg)
        if tg_success:
            print("[SUCCESS] Sent diagnostic report to your Telegram chat!")
    else:
        print("[INFO] Telegram credentials not configured.")

    print("\n==================================================")
    print("   Diagnostics Completed                          ")
    print("==================================================")

if __name__ == "__main__":
    run_diagnostics()
