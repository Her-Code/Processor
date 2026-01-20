import socket
import ssl
import configparser
import sys
import os
import random
import time
import csv
from datetime import datetime

CONFIG_PATH = "config.ini"
LOG_DIR = "benchmarks"
DATA_FILE = "data/sample.txt"

os.makedirs(LOG_DIR, exist_ok=True)

def load_config():
    """Load connection settings from config.ini"""
    config = configparser.ConfigParser()
    config.read(CONFIG_PATH)
    host = config["SETTINGS"]["HOST"]
    port = int(config["SETTINGS"]["PORT"])
    ssl_enabled = config.getboolean("SETTINGS", "SSL_ENABLED", fallback=False)
    cert_path = config["SETTINGS"].get("SSL_CERT", "cert.pem")
    key_path = config["SETTINGS"].get("SSL_KEY", "key.pem")
    ca_path = config["SETTINGS"].get("SSL_CA", cert_path)
    return host, port, ssl_enabled, cert_path, key_path, ca_path


def connect_server(host, port, ssl_enabled, cert_path, key_path, ca_path):
    """Connect to the server, optionally using SSL verification"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    if ssl_enabled:
        try:
            context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH)
            context.load_verify_locations(cafile=ca_path)
            context.check_hostname = False
            context.verify_mode = ssl.CERT_REQUIRED
            wrapped_sock = context.wrap_socket(sock, server_hostname=host)
            wrapped_sock.connect((host, port))
            print(f"[INFO] SSL handshake successful — client connected securely ✅")
            return wrapped_sock
        except Exception as e:
            print(f"[ERROR] SSL connection failed: {e}")
            sys.exit(1)
    else:
        sock.connect((host, port))
        print(f"[INFO] Plain TCP connection established ✅")
        return sock


def auto_client(client_id: int, num_messages: int = 3, delay_min: float = 0.5, delay_max: float = 1.5):
    """Simulate an automated client sending several queries using words from data/sample.txt"""
    host, port, ssl_enabled, cert_path, key_path, ca_path = load_config()
    csv_path = os.path.join(LOG_DIR, f"client_{client_id}.csv")

    # Load data once
    if not os.path.exists(DATA_FILE):
        print(f"[ERROR] Data file not found: {DATA_FILE}")
        sys.exit(1)

    with open(DATA_FILE, "r") as f:
        words = [line.strip() for line in f if line.strip()]

    if not words:
        print(f"[ERROR] No words found in {DATA_FILE}")
        sys.exit(1)

    with connect_server(host, port, ssl_enabled, cert_path, key_path, ca_path) as s, \
         open(csv_path, "w", newline="") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["timestamp", "client_id", "message", "latency_ms", "response"])

        print(f"[Client #{client_id}] Connected ✅")

        for i in range(num_messages):
            msg = random.choice(words)

            start_time = time.perf_counter()
            s.sendall(msg.encode())
            response = s.recv(1024).decode()
            latency_ms = (time.perf_counter() - start_time) * 1000

            print(f"[Client #{client_id}] Sent: {msg} | Response: {response} | {latency_ms:.2f} ms")
            writer.writerow([datetime.now().isoformat(), client_id, msg, f"{latency_ms:.2f}", response])

            time.sleep(random.uniform(delay_min, delay_max))  # jitter between messages

        print(f"[Client #{client_id}] Done. Results saved to {csv_path}")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Automated TCP client tester")
    parser.add_argument("--id", type=int, default=os.getpid() % 10000, help="Client ID (default: process-based ID)")
    parser.add_argument("--messages", type=int, default=3, help="Number of messages to send")
    parser.add_argument("--delay-min", type=float, default=0.5, help="Minimum delay between messages (seconds)")
    parser.add_argument("--delay-max", type=float, default=1.5, help="Maximum delay between messages (seconds)")
    args = parser.parse_args()

    auto_client(args.id, args.messages, args.delay_min, args.delay_max)
