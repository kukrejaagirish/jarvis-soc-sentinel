import socket
import time
import sys

def probe(port, payload=None, desc="Probe"):
    print(f"[*] Launching {desc} on port {port}...")
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(2.0)
        s.connect(("127.0.0.1", port))
        if payload:
            s.sendall(payload.encode("utf-8"))
        time.sleep(0.3)
        s.close()
        print(f"[+] Completed {desc}")
    except Exception as e:
        print(f"[-] Connection failed on port {port}: {e}")

def run_simulation(ports=[4444, 8080]):
    print("\n" + "="*50)
    print("   J.A.R.V.I.S. Threat Simulator")
    print("="*50)
    time.sleep(1)
    
    # 1. Recon Port Scan
    for p in ports:
        probe(p, desc="Stealth SYN Port Probe")
        time.sleep(1.5)

    # 2. Path Traversal Web Probe
    target_port = ports[1] if len(ports) > 1 else ports[0]
    probe(target_port, payload="GET /../../etc/passwd HTTP/1.1\r\nHost: target\r\n\r\n", desc="Path Traversal Exploit")
    time.sleep(1.5)

    # 3. Injection Probe
    probe(ports[0], payload="SELECT * FROM users WHERE '1'='1'", desc="Injection Vector")
    print("\n[+] Threat simulation finished successfully.")

if __name__ == "__main__":
    run_simulation()
