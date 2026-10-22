"""
Data Source Provider
====================
This module is designed to be easily customized. 
Plug in your own API, database query, stock ticker, or RSS feed here.

Each alert dictionary should ideally return:
{
    "id": str,          # Unique identifier to prevent repeated spam
    "title": str,       # Headline for Telegram message
    "summary": str,     # Formatted details for Telegram
    "speech": str,      # Concise, natural speech text for Alexa
    "url": str          # Optional link for Telegram button/hyperlink
}
"""

import requests
from datetime import datetime

def fetch_sample_alerts() -> list:
    """
    Example provider: Returns sample active alerts or queries a public API.
    Replace this with your real API (e.g. CoinGecko, AlphaVantage, WeatherAPI, RSS, etc.)
    """
    alerts = []
    
    # --------------------------------------------------------------------------
    # EXAMPLE: Replace this block with your actual data logic.
    # --------------------------------------------------------------------------
    # For demonstration, we simulate checking an alert condition:
    alerts.append({
        "id": f"system-welcome-{datetime.now().strftime('%Y%m%d')}",
        "title": "Smart Alert Engine Online",
        "summary": "Your serverless alert pipeline is active, connected to Telegram and Amazon Alexa.",
        "speech": "Your serverless alert pipeline is online and connected to your smart home.",
        "url": "https://github.com"
    })
    
    return alerts

def get_active_alerts() -> list:
    """
    Fetches active alerts from your chosen source.
    """
    try:
        return fetch_sample_alerts()
    except Exception as e:
        print(f"[ERROR] Failed to fetch alerts from data source: {e}")
        return []
