# import socket
# import threading
# import logging
# import configparser
# import time

# # Load config
# config = configparser.ConfigParser()
# config.read("config.ini")
# HOST = config["SETTINGS"]["HOST"]
# PORT = int(config["SETTINGS"]["PORT"])
# FILE_PATH = config["SETTINGS"]["linuxpath"]
# REREAD_ON_QUERY = config.getboolean("SETTINGS", "REREAD_ON_QUERY")

# # Setup logging
# # logging.basicConfig(filename="logs/server.log", level=logging.DEBUG,
# #                     format="%(asctime)s [%(levelname)s] %(message)s")

# logging.basicConfig(
#     filename="logs/server.log",
#     level=logging.DEBUG,
#     format="%(asctime)s [%(levelname)s] [%(threadName)s] %(message)s"
# )

# def read_file():
#     """Read all lines from the configured file."""
#     with open(FILE_PATH, "r") as f:
#         return [line.strip() for line in f.readlines()]

# lines = read_file()

# def handle_client(conn, addr):
#     print(f"[NEW CONNECTION] {addr} connected.")
#     logging.info(f"New connection from {addr}")

#     while True:
#         data = conn.recv(1024).decode().strip()
#         if not data:
#             break

#         start = time.time()
#         if REREAD_ON_QUERY:
#             current_lines = read_file()
#         else:
#             current_lines = lines

#         result = "STRING EXISTS" if data in current_lines else "STRING NOT FOUND"
#         conn.sendall(result.encode())

#         duration = (time.time() - start) * 1000
#         logging.debug(f"{addr} | {data} | {result} | {duration:.3f} ms")

#     conn.close()
#     logging.info(f"Connection closed: {addr}")

# def start_server():
#     server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
#     server.bind((HOST, PORT))
#     server.listen()
#     print(f"[LISTENING] Server running on {HOST}:{PORT}")

#     while True:
#         conn, addr = server.accept()
#         thread = threading.Thread(target=handle_client, args=(conn, addr))
#         thread.start()
#         print(f"[ACTIVE CONNECTIONS] {threading.active_count() - 1}")

# if __name__ == "__main__":
#     start_server()

# import socket
# import threading
# import logging
# import time
# from datetime import datetime
# import os

# # ===============================
# # Logging setup
# # ===============================
# logging.basicConfig(
#     level=logging.DEBUG,
#     format="%(asctime)s [%(levelname)s] [%(threadName)s] %(message)s",
#     handlers=[
#         logging.FileHandler("logs/server.log"),
#         logging.StreamHandler()
#     ]
# )

# # ===============================
# # Server configuration
# # ===============================
# HOST = "127.0.0.1"
# PORT = 5000
# DATA_FILE = "data/sample.txt"

# # ===============================
# # Load dataset
# # ===============================
# def load_dataset():
#     if not os.path.exists(DATA_FILE):
#         logging.error(f"Dataset file not found: {DATA_FILE}")
#         return []

#     with open(DATA_FILE, "r", encoding="utf-8") as f:
#         lines = [line.strip().lower() for line in f if line.strip()]

#     logging.info(f"Loaded {len(lines)} entries from {DATA_FILE}")
#     return lines

# DATASET = load_dataset()

# # ===============================
# # Client handler
# # ===============================
# def handle_client(conn, addr):
#     start_time = datetime.now()
#     logging.info(f"New connection from {addr}")

#     with conn:
#         while True:
#             data = conn.recv(1024).decode().strip().lower()
#             if not data or data == "quit":
#                 break

#             t0 = time.time()
#             response = "STRING EXISTS" if data in DATASET else "STRING NOT FOUND"
#             t1 = (time.time() - t0) * 1000  # ms

#             conn.sendall(response.encode())
#             logging.debug(f"{addr} | {data} | {response} | {t1:.3f} ms")

#     elapsed = (datetime.now() - start_time).total_seconds()
#     logging.info(f"Connection closed: {addr} (Duration: {elapsed:.1f}s)")

# # ===============================
# # Main server loop
# # ===============================
# def start_server():
#     with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
#         s.bind((HOST, PORT))
#         s.listen()
#         logging.info(f"[LISTENING] Server running on {HOST}:{PORT}")

#         try:
#             while True:
#                 conn, addr = s.accept()
#                 thread = threading.Thread(target=handle_client, args=(conn, addr))
#                 thread.start()
#         except KeyboardInterrupt:
#             logging.info("Server shutting down...")

# if __name__ == "__main__":
#     start_server()


# import socket
# import threading
# import logging
# import time
# import configparser
# import os

# # ------------------------
# # Logging Configuration
# # ------------------------
# os.makedirs("logs", exist_ok=True)
# logging.basicConfig(
#     filename="logs/server.log",
#     level=logging.DEBUG,
#     format="%(asctime)s [%(levelname)s] [%(threadName)s] %(message)s"
# )

# # ------------------------
# # Load Config
# # ------------------------
# config = configparser.ConfigParser()
# config.read("config.ini")

# HOST = config.get("SETTINGS", "HOST", fallback="127.0.0.1")
# PORT = config.getint("SETTINGS", "PORT", fallback=5000)
# DATA_FILE = config.get("SETTINGS", "linuxpath", fallback="./data/sample.txt")
# REREAD_ON_QUERY = config.getboolean("SETTINGS", "REREAD_ON_QUERY", fallback=False)

# logging.info(
#     f"[CONFIG] Loaded host={HOST}, port={PORT}, data_file={DATA_FILE}, reread_on_query={REREAD_ON_QUERY}"
# )

# # ------------------------
# # Data Loader
# # ------------------------
# def load_data():
#     if not os.path.exists(DATA_FILE):
#         logging.warning(f"Data file not found: {DATA_FILE}")
#         return set()
#     with open(DATA_FILE, "r") as f:
#         data = {line.strip() for line in f if line.strip()}
#     logging.info(f"Loaded {len(data)} entries from {DATA_FILE}")
#     return data

# data = load_data()

# # ------------------------
# # Handle Each Client
# # ------------------------
# def handle_client(conn, addr):
#     logging.info(f"New connection from {addr}")
#     try:
#         while True:
#             msg = conn.recv(1024).decode().strip()
#             if not msg:
#                 break

#             start = time.perf_counter()
#             if REREAD_ON_QUERY:
#                 global data
#                 data = load_data()

#             result = "STRING EXISTS" if msg in data else "STRING NOT FOUND"
#             elapsed = (time.perf_counter() - start) * 1000

#             logging.debug(f"{addr} | {msg} | {result} | {elapsed:.3f} ms")
#             conn.sendall(result.encode())

#     except Exception as e:
#         logging.error(f"Error handling client {addr}: {e}")
#     finally:
#         conn.close()
#         logging.info(f"Connection closed: {addr}")

# # ------------------------
# # Server Startup
# # ------------------------
# def start_server():
#     with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
#         s.bind((HOST, PORT))
#         s.listen()
#         logging.info(f"[LISTENING] Server running on {HOST}:{PORT}")

#         while True:
#             conn, addr = s.accept()
#             thread = threading.Thread(target=handle_client, args=(conn, addr))
#             thread.start()

# if __name__ == "__main__":
#     start_server()

# import socket
# import threading
# import logging
# import time
# import os
# import configparser
# from datetime import datetime

# # ===============================
# # Logging setup
# # ===============================
# logging.basicConfig(
#     level=logging.DEBUG,
#     format="%(asctime)s [%(levelname)s] [%(threadName)s] %(message)s",
#     handlers=[
#         logging.FileHandler("logs/server.log"),
#         logging.StreamHandler()
#     ]
# )

# # ===============================
# # Globals and config
# # ===============================
# config = configparser.ConfigParser()
# CONFIG_PATH = "config.ini"
# DATA_FILE = ""
# DATASET = []
# HOST = ""
# PORT = 0
# REREAD_ON_QUERY = False
# running = True  # 👈 global flag for graceful shutdown


# def load_config():
#     """Read settings from config.ini"""
#     global DATA_FILE, HOST, PORT, REREAD_ON_QUERY
#     config.read(CONFIG_PATH)
#     DATA_FILE = config["SETTINGS"]["linuxpath"]
#     REREAD_ON_QUERY = config.getboolean("SETTINGS", "REREAD_ON_QUERY", fallback=False)
#     HOST = config["SETTINGS"]["HOST"]
#     PORT = int(config["SETTINGS"]["PORT"])
#     logging.info(
#         f"[CONFIG] Loaded host={HOST}, port={PORT}, "
#         f"data_file={DATA_FILE}, reread_on_query={REREAD_ON_QUERY}"
#     )


# def load_dataset(path):
#     """Load dataset file into memory"""
#     try:
#         with open(path, "r") as f:
#             data = [line.strip() for line in f if line.strip()]
#         logging.info(f"Loaded {len(data)} entries from {path}")
#         return data
#     except FileNotFoundError:
#         logging.error(f"Dataset file not found: {path}")
#         return []


# # ===============================
# # Watcher Thread
# # ===============================
# def watch_files():
#     """Background watcher to reload config and dataset when files change"""
#     global DATASET, running
#     try:
#         config_mtime = os.path.getmtime(CONFIG_PATH)
#         data_mtime = os.path.getmtime(DATA_FILE)
#     except FileNotFoundError:
#         logging.warning("[WATCHER] Files not found at startup, skipping initial watch.")
#         return

#     while running:
#         time.sleep(3)
#         try:
#             # Check config.ini
#             new_config_mtime = os.path.getmtime(CONFIG_PATH)
#             if new_config_mtime != config_mtime:
#                 load_config()
#                 config_mtime = new_config_mtime
#                 logging.info("[WATCHER] Detected change in config.ini — reloaded configuration")

#             # Check dataset file
#             new_data_mtime = os.path.getmtime(DATA_FILE)
#             if new_data_mtime != data_mtime:
#                 DATASET = load_dataset(DATA_FILE)
#                 data_mtime = new_data_mtime
#                 logging.info(f"[WATCHER] Detected change in {DATA_FILE} — reloaded dataset")

#         except FileNotFoundError:
#             logging.warning("[WATCHER] One of the watched files disappeared — will retry.")
#             continue


# # ===============================
# # Client handler
# # ===============================
# def handle_client(conn, addr):
#     logging.info(f"New connection from {addr}")
#     with conn:
#         while True:
#             data = conn.recv(1024).decode().strip()
#             if not data or data.lower() == "quit":
#                 break

#             # Reload if REREAD_ON_QUERY=True
#             dataset = load_dataset(DATA_FILE) if REREAD_ON_QUERY else DATASET

#             t0 = time.time()
#             response = "STRING EXISTS" if data in dataset else "STRING NOT FOUND"
#             t1 = (time.time() - t0) * 1000

#             conn.sendall(response.encode())
#             logging.debug(f"{addr} | {data} | {response} | {t1:.3f} ms")

#     logging.info(f"Connection closed: {addr}")


# # ===============================
# # Server loop
# # ===============================
# def start_server():
#     """Main TCP server loop"""
#     global DATASET, running
#     load_config()
#     DATASET = load_dataset(DATA_FILE)

#     # Start watcher thread
#     watcher_thread = threading.Thread(target=watch_files, daemon=True, name="WatcherThread")
#     watcher_thread.start()

#     with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
#         s.bind((HOST, PORT))
#         s.listen()
#         logging.info(f"[LISTENING] Server running on {HOST}:{PORT}")

#         try:
#             while running:
#                 conn, addr = s.accept()
#                 thread = threading.Thread(target=handle_client, args=(conn, addr))
#                 thread.start()
#         except KeyboardInterrupt:
#             logging.info("Shutdown signal received, closing server...")
#             running = False
#         finally:
#             logging.info("Server terminated cleanly.")


# # ===============================
# # Main entry point
# # ===============================
# def main():
#     """Entry point for the TCP server"""
#     logging.info("=== Starting TCP Server (Version 0.4) ===")
#     start_server()


# if __name__ == "__main__":
#     main()


import socket
import threading
import logging
import time
import os
import ssl
import configparser
from datetime import datetime

# ===============================
# Logging setup
# ===============================
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] [%(threadName)s] %(message)s",
    handlers=[
        logging.FileHandler("logs/server.log"),
        logging.StreamHandler()
    ]
)

# ===============================
# Globals and config
# ===============================
config = configparser.ConfigParser()
CONFIG_PATH = "config.ini"
DATA_FILE = ""
DATASET = []
HOST = ""
PORT = 0
REREAD_ON_QUERY = False
SSL_ENABLED = False
SSL_CERT = ""
SSL_KEY = ""
running = True  # 👈 global flag for graceful shutdown


def load_config():
    """Read settings from config.ini"""
    global DATA_FILE, HOST, PORT, REREAD_ON_QUERY, SSL_ENABLED, SSL_CERT, SSL_KEY
    config.read(CONFIG_PATH)
    DATA_FILE = config["SETTINGS"]["linuxpath"]
    REREAD_ON_QUERY = config.getboolean("SETTINGS", "REREAD_ON_QUERY", fallback=False)
    HOST = config["SETTINGS"]["HOST"]
    PORT = int(config["SETTINGS"]["PORT"])
    SSL_ENABLED = config.getboolean("SETTINGS", "SSL_ENABLED", fallback=False)
    SSL_CERT = config["SETTINGS"].get("SSL_CERT", "")
    SSL_KEY = config["SETTINGS"].get("SSL_KEY", "")
    logging.info(
        f"[CONFIG] Loaded host={HOST}, port={PORT}, "
        f"data_file={DATA_FILE}, reread_on_query={REREAD_ON_QUERY}, ssl_enabled={SSL_ENABLED}"
    )

def load_dataset(path):
    """Load dataset file into memory"""
    try:
        with open(path, "r") as f:
            data = [line.strip() for line in f if line.strip()]
        logging.info(f"Loaded {len(data)} entries from {path}")
        return data
    except FileNotFoundError:
        logging.error(f"Dataset file not found: {path}")
        return []


# ===============================
# Watcher Thread
# ===============================
def watch_files():
    """Background watcher to reload config and dataset when files change"""
    global DATASET, running
    try:
        config_mtime = os.path.getmtime(CONFIG_PATH)
        data_mtime = os.path.getmtime(DATA_FILE)
    except FileNotFoundError:
        logging.warning("[WATCHER] Files not found at startup, skipping initial watch.")
        return

    while running:
        time.sleep(3)
        try:
            # Check config.ini
            new_config_mtime = os.path.getmtime(CONFIG_PATH)
            if new_config_mtime != config_mtime:
                load_config()
                config_mtime = new_config_mtime
                logging.info("[WATCHER] Detected change in config.ini — reloaded configuration")

            # Check dataset file
            new_data_mtime = os.path.getmtime(DATA_FILE)
            if new_data_mtime != data_mtime:
                DATASET = load_dataset(DATA_FILE)
                data_mtime = new_data_mtime
                logging.info(f"[WATCHER] Detected change in {DATA_FILE} — reloaded dataset")

        except FileNotFoundError:
            logging.warning("[WATCHER] One of the watched files disappeared — will retry.")
            continue


# ===============================
# Client handler
# ===============================
def handle_client(conn, addr):
    logging.info(f"New connection from {addr}")
    with conn:
        while True:
            data = conn.recv(1024).decode().strip()
            if not data or data.lower() == "quit":
                break

            # Reload if REREAD_ON_QUERY=True
            dataset = load_dataset(DATA_FILE) if REREAD_ON_QUERY else DATASET

            t0 = time.time()
            response = "STRING EXISTS" if data in dataset else "STRING NOT FOUND"
            t1 = (time.time() - t0) * 1000

            conn.sendall(response.encode())
            logging.debug(f"{addr} | {data} | {response} | {t1:.3f} ms")

    logging.info(f"Connection closed: {addr}")


# ===============================
# Server loop
# ===============================
def start_server():
    """Main TCP/SSL server loop"""
    global DATASET, running
    load_config()
    DATASET = load_dataset(DATA_FILE)

    # Start watcher thread
    watcher_thread = threading.Thread(target=watch_files, daemon=True, name="WatcherThread")
    watcher_thread.start()

    # Create base socket
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as base_sock:
        base_sock.bind((HOST, PORT))
        base_sock.listen()
        proto = "TLS" if SSL_ENABLED else "TCP"
        logging.info(f"[LISTENING] {proto} Server running on {HOST}:{PORT}")

        if SSL_ENABLED:
            try:
                ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
                ssl_context.load_cert_chain(certfile=SSL_CERT, keyfile=SSL_KEY)
                logging.info(f"[SSL] Secure context loaded with cert={SSL_CERT}")
            except Exception as e:
                logging.error(f"[SSL] Failed to initialize SSL: {e}")
                return

        try:
            while running:
                conn, addr = base_sock.accept()

                if SSL_ENABLED:
                    try:
                        conn = ssl_context.wrap_socket(conn, server_side=True)
                        logging.info(f"[SSL] Accepted secure connection from {addr}")
                    except ssl.SSLError as e:
                        logging.warning(f"[SSL] Failed handshake with {addr}: {e}")
                        conn.close()
                        continue

                thread = threading.Thread(target=handle_client, args=(conn, addr))
                thread.start()

        except KeyboardInterrupt:
            logging.info("Shutdown signal received, closing server...")
            running = False
        finally:
            logging.info("Server terminated cleanly.")


# ===============================
# Main entry point
# ===============================
def main():
    """Entry point for the TCP server"""
    logging.info("=== Starting TCP Server (Version 0.5) ===")
    start_server()


if __name__ == "__main__":
    main()
