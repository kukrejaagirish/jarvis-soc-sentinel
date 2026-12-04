"""
J.A.R.V.I.S. Multi-Channel Alert & Notification Engine
Integrates automated threat broadcast across Telegram, Discord, Slack, and custom Webhooks.
"""

import threading
import json
import logging
from datetime import datetime

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False

try:
    from colorama import Fore, Style
    CYAN = Fore.CYAN
    YELLOW = Fore.YELLOW
    RED = Fore.RED
    GREEN = Fore.GREEN
    RESET = Style.RESET_ALL
except ImportError:
    CYAN = YELLOW = RED = GREEN = RESET = ""

class JarvisNotifier:
    def __init__(self, config=None):
        self.config = config or {}
        self.enabled = self._get_conf("NOTIFICATIONS_ENABLED", True)
        
        # Telegram
        self.tg_enabled = self._get_conf("TELEGRAM_ENABLED", False)
        self.tg_token = self._get_conf("TELEGRAM_BOT_TOKEN", "")
        self.tg_chat_id = self._get_conf("TELEGRAM_CHAT_ID", "")
        
        # Discord
        self.discord_enabled = self._get_conf("DISCORD_ENABLED", False)
        self.discord_webhook = self._get_conf("DISCORD_WEBHOOK_URL", "")
        
        # Slack
        self.slack_enabled = self._get_conf("SLACK_ENABLED", False)
        self.slack_webhook = self._get_conf("SLACK_WEBHOOK_URL", "")
        
        # Generic Webhook
        self.webhook_enabled = self._get_conf("WEBHOOK_ENABLED", False)
        self.webhook_url = self._get_conf("WEBHOOK_URL", "")

    def _get_conf(self, key, default):
        import os
        if hasattr(self.config, key):
            val = getattr(self.config, key)
            return val
        if isinstance(self.config, dict) and key in self.config:
            return self.config[key]
        return os.environ.get(key, default)

    def _send_telegram(self, threat):
        if not self.tg_token or not self.tg_chat_id or self.tg_token.startswith("YOUR_"):
            return
        url = f"https://api.telegram.org/bot{self.tg_token}/sendMessage"
        text = (
            f"🚨 *J.A.R.V.I.S. SOC THREAT ALERT*\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"⚠️ *Severity:* `{threat.get('severity', 'UNKNOWN')}`\n"
            f"🎯 *Target Port:* `{threat.get('port')}`\n"
            f"👾 *Attacker IP:* `{threat.get('ip')}`\n"
            f"🔍 *Threat Category:* {threat.get('desc')}\n"
            f"📦 *Payload:* `{threat.get('payload', 'None')[:80]}`\n"
            f"🛡️ *Action:* {threat.get('action', 'Logged')}\n"
            f"⏰ *Time:* `{threat.get('timestamp')}`\n"
            f"━━━━━━━━━━━━━━━━━━━━"
        )
        data = {"chat_id": self.tg_chat_id, "text": text, "parse_mode": "Markdown"}
        try:
            requests.post(url, json=data, timeout=5)
        except Exception as e:
            logging.debug(f"Telegram dispatch failed: {e}")

    def _send_discord(self, threat):
        if not self.discord_webhook or self.discord_webhook.startswith("YOUR_"):
            return
        
        severity = threat.get("severity", "LOW")
        color = 0xE74C3C if severity == "HIGH" else (0xF1C40F if severity == "MEDIUM" else 0x3498DB)
        
        embed = {
            "title": f"🛡️ J.A.R.V.I.S. Security Alert [{severity}]",
            "description": f"Decoy Honeypot intercepted an unauthorized connection.",
            "color": color,
            "fields": [
                {"name": "Attacker IP", "value": f"`{threat.get('ip')}`", "inline": True},
                {"name": "Decoy Port", "value": f"`{threat.get('port')}`", "inline": True},
                {"name": "Threat Classification", "value": threat.get('desc', 'Unknown'), "inline": False},
                {"name": "Payload Sample", "value": f"```{threat.get('payload', 'None')[:100]}```", "inline": False},
                {"name": "Defense Action", "value": threat.get('action', 'Logged'), "inline": True},
                {"name": "Detection Timestamp", "value": threat.get('timestamp', ''), "inline": True}
            ],
            "footer": {"text": "J.A.R.V.I.S. Autonomous SOC Sentinel"}
        }
        payload = {"username": "J.A.R.V.I.S. Sentinel", "embeds": [embed]}
        try:
            requests.post(self.discord_webhook, json=payload, timeout=5)
        except Exception as e:
            logging.debug(f"Discord dispatch failed: {e}")

    def _send_slack(self, threat):
        if not self.slack_webhook or self.slack_webhook.startswith("YOUR_"):
            return
        severity = threat.get("severity", "LOW")
        payload = {
            "blocks": [
                {
                    "type": "header",
                    "text": {"type": "plain_text", "text": f"🚨 J.A.R.V.I.S. Intrusion Alert: {severity}", "emoji": True}
                },
                {
                    "type": "section",
                    "fields": [
                        {"type": "mrkdwn", "text": f"*Attacker IP:*\n`{threat.get('ip')}`"},
                        {"type": "mrkdwn", "text": f"*Target Port:*\n`{threat.get('port')}`"},
                        {"type": "mrkdwn", "text": f"*Type:*\n{threat.get('desc')}"},
                        {"type": "mrkdwn", "text": f"*Status:*\n{threat.get('action', 'Monitored')}"}
                    ]
                },
                {
                    "type": "context",
                    "elements": [{"type": "mrkdwn", "text": f"Captured at: {threat.get('timestamp')}"}]
                }
            ]
        }
        try:
            requests.post(self.slack_webhook, json=payload, timeout=5)
        except Exception as e:
            logging.debug(f"Slack dispatch failed: {e}")

    def _send_generic_webhook(self, threat):
        if not self.webhook_url or self.webhook_url.startswith("YOUR_"):
            return
        try:
            requests.post(self.webhook_url, json={"event": "THREAT_DETECTED", "data": threat}, timeout=5)
        except Exception as e:
            logging.debug(f"Generic Webhook dispatch failed: {e}")

    def broadcast_threat(self, threat_data):
        if not self.enabled or not HAS_REQUESTS:
            return

        def _dispatch():
            dispatched = []
            if self.tg_enabled:
                self._send_telegram(threat_data)
                dispatched.append("Telegram")
            if self.discord_enabled:
                self._send_discord(threat_data)
                dispatched.append("Discord")
            if self.slack_enabled:
                self._send_slack(threat_data)
                dispatched.append("Slack")
            if self.webhook_enabled:
                self._send_generic_webhook(threat_data)
                dispatched.append("Webhook")
            if dispatched:
                print(f"{CYAN}[🔔 Alerts Dispatched]{RESET} Sent to: {', '.join(dispatched)}")

        # Run dispatch asynchronously so socket monitoring is never delayed
        t = threading.Thread(target=_dispatch, daemon=True)
        t.start()
