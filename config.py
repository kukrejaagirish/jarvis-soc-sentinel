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
