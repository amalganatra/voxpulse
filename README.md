<p align="center">
  <img src="assets/alexa_alert_kit_banner.jpg" alt="AlexaAlertKit - Customizable Serverless Alerts for Amazon Echo & Telegram" width="100%" style="border-radius: 12px; box-shadow: 0 8px 30px rgba(0,0,0,0.3);" />
</p>

# ⚡ AlexaAlertKit — Customizable Serverless Alerts for Amazon Echo & Telegram

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white" alt="Python Version" />
  <img src="https://img.shields.io/badge/Serverless-100%25-brightgreen?logo=github-actions&logoColor=white" alt="Serverless" />
  <img src="https://img.shields.io/badge/Amazon%20Alexa-Supported-orange?logo=amazon-alexa&logoColor=white" alt="Alexa" />
  <img src="https://img.shields.io/badge/Telegram%20Bot-Interactive-blue?logo=telegram&logoColor=white" alt="Telegram" />
  <img src="https://img.shields.io/badge/Hosting%20Cost-%240%2Fmonth-success" alt="Cost" />
  <img src="https://img.shields.io/badge/License-GPLv3-blue" alt="License" />
</p>

> **AlexaAlertKit is an autonomous, customizable open-source framework that pairs scheduled GitHub Actions with real-time Amazon Echo (Alexa) voice announcements and interactive Telegram messaging — with zero server maintenance and $0 hosting costs.**

---

## ⚡ The Problem & The Solution

Most notification bots are either:
1. **Silent:** They send messages to Slack or Telegram that sit unread in your pocket while you work or sleep.
2. **Expensive:** They require maintaining a 24/7 VPS (AWS, DigitalOcean, Heroku) or complex database infrastructure just to poll an API.

**This project bridges the gap:**
* **Real Smart Home Audio:** Streams dynamic Text-to-Speech (TTS) announcements directly to your **Amazon Echo / Echo Show** hardware the moment an event happens.
* **Dual-Channel Confirmation:** Simultaneously delivers a rich HTML notification card to your private **Telegram** chat.
* **Visual Chime:** Turns on the physical **yellow notification ring / on-screen banner** on your Echo.
* **100% Serverless:** Runs entirely on free GitHub Actions scheduled runners with automated Git-based state persistence.

---

## 🏗️ Architecture

```mermaid
flowchart TD
    subgraph Cloud ["GitHub Actions (Serverless Runner)"]
        Cron["Cron Schedule / Manual Dispatch"] --> Runner["Python Pipeline (main.py)"]
        Runner --> Fetch["1. Data Fetcher (core/data_source.py)"]
        Runner --> Commands["2. Command Auditor (alerts/telegram.py)"]
        Runner --> JournalCheck{"3. Already Announced?"}
        JournalCheck -- Yes --> Skip["Skip (Prevent Spam)"]
        JournalCheck -- No --> Dispatch["4. Multi-Channel Dispatch"]
        Dispatch --> GitCommit["5. Auto-Commit Ledger (alerts_journal.json)"]
    end

    subgraph Channels ["Notification Hub"]
        Dispatch -->|POST /announce| VM["Voice Monkey v3 API"]
        Dispatch -->|POST /NotifyMe| NM["Notify Me API"]
        Dispatch -->|POST /sendMessage| TG["Telegram Bot API"]
    end

    subgraph Hardware ["Your Devices"]
        VM -->|Spoken TTS| Echo["🗣️ Amazon Echo / Echo Show"]
        NM -->|Yellow Ring / Banner| Light["💡 Echo Notification Light"]
        TG -->|Interactive Card| Phone["📱 Mobile Phone / Desktop"]
    end
```

---

## 🌟 Key Features

* **🗣️ Dynamic Echo Voice Announcements:** Uses Voice Monkey v3 to speak live, dynamic text out loud on your Echo hardware (supports both **Speakers** and **Routine Triggers**).
* **💡 Visual Hardware Ring Light:** Leverages Notify Me API to illuminate the physical yellow notification light on your Echo so you never miss an alert when away from your desk.
* **📱 Two-Way Interactive Telegram Hub:**
  * Sends rich HTML formatted cards with action links.
  * Listens for slash commands: `/test` (triggers instant hardware diagnostic), `/stop` or `/mute` (mutes voice alerts), and `/start` (un-mutes).
* **💾 Zero-Database State Persistence:** Solves the ephemeral runner problem of CI/CD by auto-committing `alerts_journal.json` back to your repo. It remembers past alerts and guarantees **zero duplicate notifications**.
* **🌙 Smart Quiet-Hours Guard:** Automatically mutes spoken announcements during nighttime hours (e.g. 10 PM – 7 AM) while still sending silent Telegram alerts. Manual test runs automatically bypass quiet hours.
* **🔌 5-Minute Plug-and-Play Extensibility:** Swap out the sample data fetcher with any REST API, crypto price tracker, server health monitor, or RSS feed in under 10 lines of code.

---

## 🎯 What Can You Build With This?

| Use Case | Example Spoken Announcement | Example Telegram Card |
| :--- | :--- | :--- |
| **📈 Crypto / Stock Alert** | *"Bitcoin has crossed 75,000 dollars on high volume."* | Price, 24h change, target level, and chart link |
| **🚨 DevOps / Server Health** | *"Production API response time exceeded 800 milliseconds."* | Endpoint, error code, latency chart, and logs |
| **🌤️ Weather & Commute** | *"Severe thunderstorm warning issued for your area until 5 PM."* | Radar link, rainfall intensity, and safety tips |
| **🛒 E-Commerce & Deals** | *"Price drop alert! Sony headphones are now 40% off."* | Product image, discounted price, and store link |
| **📰 News & RSS Feed** | *"Breaking news: Space agency launches new Mars mission."* | Article summary, author, and reading link |

---

## 🚀 Quickstart Guide (Deploy in 3 Minutes)

### Step 1: Fork or Clone This Repository
```bash
git clone https://github.com/amalganatra/voxpulse.git
cd voxpulse
```

### Step 2: Configure Your Free Accounts (No Credit Card Needed)
1. **Telegram Bot (1 min):**
   * Message [@BotFather](https://t.me/BotFather) on Telegram $\rightarrow$ `/newbot` $\rightarrow$ copy your **`TELEGRAM_BOT_TOKEN`**.
   * Message [@userinfobot](https://t.me/userinfobot) to get your numerical **`TELEGRAM_CHAT_ID`**.
2. **Alexa Voice Monkey (1 min):**
   * Sign into [voicemonkey.io](https://voicemonkey.io) with Amazon.
   * Go to **Manage Devices** $\rightarrow$ **Speakers** $\rightarrow$ click **Add Speaker** $\rightarrow$ select your Echo device.
   * Copy your **API Token** from the dashboard.
3. **Alexa Notify Me (Optional, 30 secs):**
   * Enable the **"Notify Me"** Skill in your Amazon Alexa mobile app.
   * Check your email for your unique **Access Code**.

### Step 3: Add GitHub Secrets
In your GitHub repository, navigate to **Settings $\rightarrow$ Secrets and variables $\rightarrow$ Actions** and add:

| Secret Name | Description | Required? |
| :--- | :--- | :--- |
| `TELEGRAM_BOT_TOKEN` | Token from @BotFather | **Yes** |
| `TELEGRAM_CHAT_ID` | Your numerical Chat ID | **Yes** |
| `VOICEMONKEY_TOKEN` | API Token from voicemonkey.io | **Yes** (for voice) |
| `VOICEMONKEY_DEVICE` | Name of your Speaker (e.g. `alerts`) | Optional (auto-detected) |
| `NOTIFY_ME_ACCESS_CODE` | Code from Notify Me Alexa skill | Optional (for yellow light) |

### Step 4: Enable Workflow Write Permissions
GitHub Actions needs permission to commit the check history ledger (`alerts_journal.json`):
1. Go to **Settings $\rightarrow$ Actions $\rightarrow$ General**.
2. Scroll to **Workflow permissions**.
3. Select **"Read and write permissions"** $\rightarrow$ click **Save**.

### Step 5: Test Your Hardware!
1. Go to the **Actions** tab in GitHub.
2. Select **"Test Hardware & Alerts"** on the left.
3. Click **Run workflow**.
4. In ~10 seconds, your Echo will announce the test message and your phone will receive the Telegram confirmation!

---

## 🔌 How to Add Your Own Data Source

All business logic lives inside [`core/data_source.py`](core/data_source.py). To monitor your own custom API, simply return a list of alert dictionaries:

```python
# core/data_source.py
import requests

def get_active_alerts() -> list:
    # 1. Fetch data from your API
    res = requests.get("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd").json()
    price = res["bitcoin"]["usd"]

    alerts = []
    # 2. Check your threshold
    if price > 70000:
        alerts.append({
            "id": f"btc-above-70k-{price}", # Unique ID ensures you're only notified once
            "title": "🚀 Bitcoin Milestone Reached!",
            "summary": f"Bitcoin is currently trading at <b>${price:,}</b>.",
            "speech": f"Attention. Bitcoin has crossed {price:,} dollars.",
            "url": "https://www.coingecko.com/en/coins/bitcoin"
        })

    return alerts
```

---

## 📁 Repository Structure

```text
alexa-alert-kit/
│
├── .github/
│   └── workflows/
│       ├── alerts.yml               # Automated cron schedule + state persistence
│       └── test_hardware.yml        # 1-click manual test workflow
│
├── core/                            # 🧠 Business Logic
│   ├── config.py                    # Environment & secrets validator
│   ├── data_source.py               # Plug-and-play data provider (customizable)
│   └── journal.py                   # Zero-database Git state persistence
│
├── alerts/                          # 📢 Multi-Channel Notification Hub
│   ├── alexa.py                     # Voice Monkey v3 TTS & Notify Me yellow ring
│   └── telegram.py                  # Telegram message cards & slash command handler
│
├── tools/                           # 🧪 Diagnostics & Triage
│   └── diagnostics.py               # Standalone hardware test utility
│
├── main.py                          # 🚀 Primary application orchestrator
├── requirements.txt                 # 📦 Python package requirements
├── .env.example                     # 🔑 Safe configuration template
├── .gitignore                       # 🚫 Clean git tracking rules
└── README.md                        # 📖 Documentation
```

---

## 💬 Telegram Slash Commands

You can interact with your pipeline directly from your personal Telegram chat:

* `/test` or `/testalexa`: Immediately triggers an end-to-end diagnostic test on your Alexa hardware and replies with API status.
* `/stop` or `/mute`: Silences spoken Alexa announcements (silent Telegram messages continue).
* `/start` or `/resume`: Restores voice announcements.

---

## ❓ Frequently Asked Questions

<details>
<summary><b>Does my computer need to stay on?</b></summary>
No! Everything executes in the cloud inside GitHub's infrastructure on scheduled virtual environments. Your PC can be completely turned off.
</details>

<details>
<summary><b>Which Echo devices are supported?</b></summary>
Every generation of Amazon Echo, Echo Dot, Echo Show, Echo Studio, and Echo Flex is supported via the official Voice Monkey and Notify Me Alexa skills.
</details>

<details>
<summary><b>Will Alexa wake me up in the middle of the night?</b></summary>
No. The engine includes configurable quiet hours (defaults to 10 PM – 7 AM in your configured timezone). Spoken audio is suppressed during quiet hours, while Telegram cards are still delivered quietly.
</details>

<details>
<summary><b>Is there any cost?</b></summary>
Zero. GitHub Actions provides 2,000 free runner minutes per month (this workflow uses under 30 minutes/month). Voice Monkey and Notify Me both have generous free tiers.
</details>

---

## 📄 License
This project is open-source under the [GNU General Public License v3.0](LICENSE). Feel free to fork, customize, and build your own smart notification automations!

*Independent open-source project; not affiliated with or endorsed by Amazon or Telegram.*
