# import socket
# import threading
# import time
# import pytest
# import server

# HOST = "127.0.0.1"
# PORT = 9000

# @pytest.fixture(scope="session", autouse=True)
# def run_server():
#     """Start your server in a background thread."""
#     t = threading.Thread(target=server.start_server, daemon=True)
#     t.start()
#     time.sleep(2)  # Allow server to boot
#     yield
#     server.running = False  # Trigger graceful shutdown
#     time.sleep(1)

# def test_server_accepts_connection():
#     """Test that the server accepts a connection and responds."""
#     with socket.create_connection((HOST, PORT), timeout=3) as s:
#         s.sendall(b"apple")
#         data = s.recv(1024).decode().strip()
#     assert data in ["STRING EXISTS", "STRING NOT FOUND"]

# def test_server_handles_multiple_clients():
#     """Test multiple concurrent client connections."""
#     def send_message(msg):
#         with socket.create_connection((HOST, PORT)) as s:
#             s.sendall(msg.encode())
#             return s.recv(1024).decode().strip()

#     messages = ["apple", "banana", "grape", "mango", "orange"]
#     results = []

#     threads = []
#     for msg in messages:
#         t = threading.Thread(target=lambda m=msg: results.append(send_message(m)))
#         threads.append(t)
#         t.start()

#     for t in threads:
#         t.join()

#     assert len(results) == len(messages)
#     assert all(r in ["STRING EXISTS", "STRING NOT FOUND"] for r in results)

import socket
import ssl
import threading
import time
import pytest
import configparser
import server


def is_port_open(host, port):
    """Return True if the port is open (something is already listening)."""
    try:
        with socket.create_connection((host, port), timeout=1):
            return True
    except (ConnectionRefusedError, OSError):
        return False


# --- Load configuration from config.ini ---
config = configparser.ConfigParser()
config.read("config.ini")

HOST = config["SETTINGS"].get("HOST", "127.0.0.1")
PORT = int(config["SETTINGS"].get("PORT", 5000))
SSL_ENABLED = config.getboolean("SETTINGS", "SSL_ENABLED", fallback=False)


@pytest.fixture(scope="session", autouse=True)
def ensure_server_running():
    """
    If the configured server is already running, connect directly.
    Otherwise, start it in a background thread for the tests.
    """
    if is_port_open(HOST, PORT):
        print(f"[INFO] Server already running on {HOST}:{PORT}")
        yield
        return

    print(f"[INFO] Starting test server on {HOST}:{PORT}")
    t = threading.Thread(target=server.start_server, daemon=True)
    t.start()
    time.sleep(2)  # Give the server time to initialize
    yield

    if hasattr(server, "running"):
        server.running = False
    time.sleep(1)


def ssl_wrap_socket(sock):
    """Return SSL-wrapped socket if SSL is enabled, else raw socket."""
    if not SSL_ENABLED:
        return sock
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    return context.wrap_socket(sock, server_hostname=HOST)


def test_server_accepts_connection():
    """Ensure the server accepts a connection and responds."""
    with socket.create_connection((HOST, PORT), timeout=3) as sock:
        with ssl_wrap_socket(sock) as s:
            s.sendall(b"apple")
            data = s.recv(1024).decode().strip()
    assert data in ["STRING EXISTS", "STRING NOT FOUND"]


def test_server_handles_multiple_clients():
    """Test multiple concurrent client connections."""

    def send_message(msg):
        with socket.create_connection((HOST, PORT)) as sock:
            with ssl_wrap_socket(sock) as s:
                s.sendall(msg.encode())
                return s.recv(1024).decode().strip()

    messages = ["apple", "banana", "grape", "mango", "orange"]
    results = []

    threads = []
    for msg in messages:
        t = threading.Thread(target=lambda m=msg: results.append(send_message(m)))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    assert len(results) == len(messages)
    assert all(r in ["STRING EXISTS", "STRING NOT FOUND"] for r in results)
