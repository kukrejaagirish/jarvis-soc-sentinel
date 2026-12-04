import socket
import threading
import subprocess
import platform
import time
import os
import sys
from datetime import datetime

try:
    import config
except ImportError:
    config = None

try:
    from notifier import JarvisNotifier
except ImportError:
    JarvisNotifier = None

try:
    import pyttsx3
    HAS_VOICE = True
except ImportError:
    HAS_VOICE = False

try:
    from colorama import init, Fore, Style
    init(autoreset=True)
    RED = Fore.RED
    GREEN = Fore.GREEN
    CYAN = Fore.CYAN
    YELLOW = Fore.YELLOW
    MAGENTA = Fore.MAGENTA
    RESET = Style.RESET_ALL
except ImportError:
    RED = GREEN = CYAN = YELLOW = MAGENTA = RESET = ""

class JarvisVoice:
    def __init__(self, rate=170):
        self.enabled = HAS_VOICE and (getattr(config, "VOICE_ENABLED", True) if config else True)
        self.engine = None
        if self.enabled:
            try:
                self.engine = pyttsx3.init()
                self.engine.setProperty("rate", getattr(config, "VOICE_RATE", rate) if config else rate)
            except Exception:
                self.enabled = False

    def speak(self, phrase):
        print(f"{CYAN}[J.A.R.V.I.S.]: {phrase}{RESET}")
        if self.enabled and self.engine:
            try:
                self.engine.say(phrase)
                self.engine.runAndWait()
            except Exception:
                pass

class JarvisSentinel:
    def __init__(self, ports=None, auto_block=None, log_file=None):
        self.ports = ports or (config.DECOY_PORTS if config else [4444, 8080, 2222])
        self.auto_block = auto_block if auto_block is not None else (config.AUTO_BLOCK if config else False)
        self.log_file = log_file or (config.LOG_FILE if config else "attacks.log")
        self.voice = JarvisVoice()
        self.notifier = JarvisNotifier(config=config) if JarvisNotifier else None
        self.os_type = platform.system().lower()
        self.running = True
        self.blocked_ips = set()

    def log_event(self, ip, port, severity, payload):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entry = f"[{timestamp}] [SEVERITY: {severity}] IP: {ip} -> Port: {port} | Payload: {payload}\n"
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(entry)

    def analyze_payload(self, data):
        data_str = data.decode("utf-8", errors="ignore").lower()
        if any(kw in data_str for kw in ["union select", "' or '", "exec(", "<script>"]):
            return "HIGH", "Injection Attempt"
        if any(kw in data_str for kw in ["/etc/passwd", "..\\", "../", "cmd.exe"]):
            return "HIGH", "Path Traversal / OS Recon"
        if len(data) > 0:
            return "MEDIUM", "Active Service Probe"
        return "LOW", "Silent Port Scan"

    def block_ip(self, ip):
        if ip in self.blocked_ips or ip in ["127.0.0.1", "::1"]:
            return False

        print(f"{RED}[!] Executing defense protocol against: {ip}{RESET}")
        blocked = False
        try:
            if "windows" in self.os_type:
                rule_name = f"JARVIS_Block_{ip.replace(':', '_')}"
                cmd = f'netsh advfirewall firewall add rule name="{rule_name}" dir=in action=block remoteip={ip}'
                res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
                blocked = (res.returncode == 0)
            elif "linux" in self.os_type:
                cmd = f"iptables -A INPUT -s {ip} -j DROP"
                res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
                blocked = (res.returncode == 0)
            else:
                print(f"{YELLOW}[*] Simulated block on unsupported OS for {ip}{RESET}")
                blocked = True
        except Exception as e:
            print(f"{RED}Firewall execution error: {e}{RESET}")

        if blocked:
            self.blocked_ips.add(ip)
            self.voice.speak(f"Threat neutralized. Perimeter locked against IP {ip}.")
            return True
        else:
            print(f"{YELLOW}[!] Notice: Run as Administrator / root to enforce live firewall rules.{RESET}")
            return False

    def handle_connection(self, client, addr, port):
        attacker_ip = addr[0]
        try:
            client.settimeout(3.0)
            data = client.recv(1024)
        except Exception:
            data = b""

        severity, desc = self.analyze_payload(data)
        preview = data.decode("utf-8", errors="ignore").replace("\n", " ")[:60]
        self.log_event(attacker_ip, port, severity, preview)

        print(f"\n{RED}=== INTRUSION ALERT ==={RESET}")
        print(f"Source: {YELLOW}{attacker_ip}{RESET} | Port: {CYAN}{port}{RESET} | Severity: {MAGENTA}{severity}{RESET}")
        print(f"Type: {desc}")
        if preview:
            print(f"Payload Preview: {preview}")

        self.voice.speak(f"Alert. Intruder detected on port {port}. Originating from {attacker_ip}.")

        action_taken = "Logged"
        if self.auto_block:
            was_blocked = self.block_ip(attacker_ip)
            action_taken = "Active Block Enforced" if was_blocked else "Block Attempted"
        else:
            print(f"{YELLOW}[?] Command Required: Block IP {attacker_ip}? (y/n): {RESET}", end="", flush=True)

        # Dispatch multi-channel notifications
        if self.notifier:
            threat_payload = {
                "ip": attacker_ip,
                "port": port,
                "severity": severity,
                "desc": desc,
                "payload": preview or "None",
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "action": action_taken
            }
            self.notifier.broadcast_threat(threat_payload)

        try:
            client.close()
        except Exception:
            pass

    def listen_on_port(self, port):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind(("0.0.0.0", port))
            sock.listen(10)
            print(f"{GREEN}[+] Decoy honeypot live on port {port}{RESET}")
            while self.running:
                client, addr = sock.accept()
                t = threading.Thread(target=self.handle_connection, args=(client, addr, port), daemon=True)
                t.start()
        except Exception as e:
            print(f"{RED}[-] Failed to bind port {port}: {e}{RESET}")

    def start(self):
        print(f"{CYAN}{'='*50}")
        print(f"   J.A.R.V.I.S. CYBER DEFENSE SENTINEL v1.2")
        print(f"   Stark Industries Threat Operations Center")
        print(f"{'='*50}{RESET}")
        self.voice.speak("J.A.R.V.I.S. defense protocols initialized. Perimeter surveillance active.")

        threads = []
        for port in self.ports:
            t = threading.Thread(target=self.listen_on_port, args=(port,), daemon=True)
            t.start()
            threads.append(t)

        print(f"{GREEN}[*] All sentinels deployed. Press Ctrl+C to terminate.{RESET}")
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.running = False
            self.voice.speak("Shutting down security perimeter. Goodbye, sir.")

if __name__ == "__main__":
    sentinel = JarvisSentinel(auto_block=True)
    sentinel.start()
