# 🛡️ J.A.R.V.I.S. SOC Sentinel

> **Autonomous Cyber Defense & Intrusion Response System**  
> *Inspired by Stark Industries Security Protocols*

J.A.R.V.I.S. SOC Sentinel is a real-time honeypot surveillance and automated intrusion defense agent. It monitors decoy ports across your network perimeter, inspects incoming payloads for malicious signatures, alerts you with offline voice feedback, dispatches instant multi-channel security alerts (Telegram, Discord, Slack), and automatically deploys native firewall rules (Windows Defender Firewall or Linux iptables) to neutralize threats.

---

## 📸 Live Terminal Operations

### J.A.R.V.I.S. Defense Grid & Intrusion Response
![JARVIS Defense Grid](https://airtap.ai/files/blob_3n9oYfeGG6CGC1IwHViQUBvwHf2h/sentinel_output.png)

### Threat Simulator & Incident Audit Trail
![Attack Simulator & Log Audit](https://airtap.ai/files/blob_L4T9p20xyLfYnWbvQWMvE8KJVTFt/simulator_output_v2.png)

---

## ✨ Features

- **Decoy Honeypot Grid**: Listens on multiple customizable decoy ports (e.g. `4444`, `8080`, `2222`) to capture unauthorized scans and probes.
- **Deep Payload Inspection**: Analyzes incoming byte streams in real-time to categorize threats:
  - `LOW`: Stealth port scans and connection probes
  - `MEDIUM`: Service interrogation and generic queries
  - `HIGH`: Active exploitation attempts
- **Multi-Channel Alert Dispatcher (v1.2)**: Broadcasts real-time alerts with rich cards and attack metadata to:
  - 📱 **Telegram Bot**: Instant mobile alerts
  - 🎮 **Discord Webhook**: Color-coded embed cards
  - 💬 **Slack Webhook**: Incident response team notifications
  - 🌐 **Generic Webhooks**: Direct feed into external SIEM/SOAR platforms
- **Voice Feedback Engine**: Integrated with `pyttsx3` for an offline J.A.R.V.I.S. voice experience that announces intrusions and defensive countermeasures.
- **Active Firewall Enforcement**:
  - **Windows**: Dynamically adds block rules using `netsh advfirewall`
  - **Linux**: Enforces packet drops using `iptables`
- **Interactive & Autonomous Modes**: Toggle between asking for manual authorization or auto-blocking attackers.
- **Attack Simulation Suite**: Comes with a built-in attack simulator (`simulator.py`) to verify defense readiness.

---

## 🚀 Quickstart

### 1. Clone the Repository
```bash
git clone https://github.com/kukrejaagirish/jarvis-soc-sentinel.git
cd jarvis-soc-sentinel
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Launch Sentinel
> **Note**: Run your terminal as **Administrator** (Windows) or with **sudo** (Linux) to allow the sentinel to modify firewall rules.

```bash
python sentinel.py
```

---

## 🎯 Testing with Threat Simulator

Open a secondary terminal window and launch the simulator:

```bash
python simulator.py
```

Watch J.A.R.V.I.S. detect the intrusions, announce them over audio, dispatch multi-channel alerts, and isolate the attack vector!

---

## ⚙️ Configuration (`config.py`)

You can customize honeypot ports and behavior in `config.py`:

```python
DECOY_PORTS = [4444, 8080, 2222]
AUTO_BLOCK = False  # Set to True for autonomous counter-strikes
VOICE_ENABLED = True
VOICE_RATE = 175
LOG_FILE = "attacks.log"

# Multi-Channel Alert Configuration
NOTIFICATIONS_ENABLED = True

# Telegram
TELEGRAM_ENABLED = False
TELEGRAM_BOT_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"
TELEGRAM_CHAT_ID = "YOUR_TELEGRAM_CHAT_ID"

# Discord
DISCORD_ENABLED = False
DISCORD_WEBHOOK_URL = "YOUR_DISCORD_WEBHOOK_URL"

# Slack
SLACK_ENABLED = False
SLACK_WEBHOOK_URL = "YOUR_SLACK_WEBHOOK_URL"
```

---

## 📜 Incident Audit Logs

All events are recorded in `attacks.log` with timestamps, origin IPs, targeted ports, and payload snippets:

```
[2026-12-04 14:01:29] [SEVERITY: LOW]  IP: 192.168.1.15 -> Port: 4444 | Payload: Silent Port Scan Probe
[2026-12-04 14:01:30] [SEVERITY: HIGH] IP: 192.168.1.15 -> Port: 8080 | Payload: Path Traversal Attack Signature
[2026-12-04 14:01:32] [SEVERITY: HIGH] IP: 192.168.1.15 -> Port: 4444 | Payload: SQL Injection Attack Signature
```

---

## 👨‍💻 Author & Creator

**Mr. Girish Ramesh Kukreja**  
GitHub: [@kukrejaagirish](https://github.com/kukrejaagirish)  
LinkedIn: [Girish Ramesh Kukreja](https://www.linkedin.com/in/girish-ramesh-kukreja-a12b37365)
