# JARVIS SOC Sentinel Configuration

# Ports to listen on as decoy honeypots
DECOY_PORTS = [4444, 8080, 2222]

# If True, automatically blocks malicious IPs without prompt.
# If False, asks for manual user approval before adding firewall rules.
AUTO_BLOCK = False

# Voice alert settings
VOICE_ENABLED = True
VOICE_RATE = 175

# File to record threat events
LOG_FILE = "attacks.log"

# ============================================================
# MULTI-CHANNEL NOTIFICATIONS & INTEGRATIONS
# ============================================================
NOTIFICATIONS_ENABLED = True

# Telegram Bot Alerts
TELEGRAM_ENABLED = False
TELEGRAM_BOT_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"
TELEGRAM_CHAT_ID = "YOUR_TELEGRAM_CHAT_ID"

# Discord Webhook Alerts
DISCORD_ENABLED = False
DISCORD_WEBHOOK_URL = "YOUR_DISCORD_WEBHOOK_URL"

# Slack Webhook Alerts
SLACK_ENABLED = False
SLACK_WEBHOOK_URL = "YOUR_SLACK_WEBHOOK_URL"

# Generic Webhook (SIEM / SOAR / Custom Endpoint)
WEBHOOK_ENABLED = False
WEBHOOK_URL = "YOUR_CUSTOM_WEBHOOK_URL"
