# import socket

# HOST = "127.0.0.1"
# PORT = 5000

# with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
#     s.connect((HOST, PORT))
#     print("Connected to server.\nType something to search (or 'quit' to exit):")

#     while True:
#         msg = input("> ").strip()
#         if msg.lower() == "quit":
#             break
#         s.sendall(msg.encode())
#         response = s.recv(1024).decode()
#         print("Response:", response)


# import socket
# import ssl
# import configparser
# import sys

# CONFIG_PATH = "config.ini"


# def load_config():
#     """Load connection settings from config.ini"""
#     config = configparser.ConfigParser()
#     config.read(CONFIG_PATH)
#     host = config["SETTINGS"]["HOST"]
#     port = int(config["SETTINGS"]["PORT"])
#     ssl_enabled = config.getboolean("SETTINGS", "SSL_ENABLED", fallback=False)
#     cert_path = config["SETTINGS"].get("SSL_CERT", "cert.pem")
#     key_path = config["SETTINGS"].get("SSL_KEY", "key.pem")
#     return host, port, ssl_enabled, cert_path, key_path


# def connect_server(host, port, ssl_enabled, cert_path, key_path):
#     """Connect to the server, optionally using SSL"""
#     sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
#     if ssl_enabled:
#         print(f"[INFO] SSL enabled — connecting securely to {host}:{port}")
#         try:
#             context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH)
#             context.check_hostname = False
#             context.verify_mode = ssl.CERT_NONE
#             wrapped_sock = context.wrap_socket(sock, server_hostname=host)
#             wrapped_sock.connect((host, port))
#             return wrapped_sock
#         except Exception as e:
#             print(f"[ERROR] SSL connection failed: {e}")
#             sys.exit(1)
#     else:
#         print(f"[INFO] Connecting via plain TCP to {host}:{port}")
#         sock.connect((host, port))
#         return sock


# def main():
#     host, port, ssl_enabled, cert_path, key_path = load_config()
#     with connect_server(host, port, ssl_enabled, cert_path, key_path) as s:
#         print("Connected to server.\nType something to search (or 'quit' to exit):")

#         while True:
#             msg = input("> ").strip()
#             if msg.lower() == "quit":
#                 break
#             s.sendall(msg.encode())
#             response = s.recv(1024).decode()
#             print("Response:", response)


# if __name__ == "__main__":
#     main()

import socket
import ssl
import configparser
import sys

CONFIG_PATH = "config.ini"

def load_config():
    """Load connection settings from config.ini"""
    config = configparser.ConfigParser()
    config.read(CONFIG_PATH)
    host = config["SETTINGS"]["HOST"]
    port = int(config["SETTINGS"]["PORT"])
    ssl_enabled = config.getboolean("SETTINGS", "SSL_ENABLED", fallback=False)
    cert_path = config["SETTINGS"].get("SSL_CERT", "cert.pem")
    key_path = config["SETTINGS"].get("SSL_KEY", "key.pem")
    ca_path = config["SETTINGS"].get("SSL_CA", cert_path)  # default to same cert
    return host, port, ssl_enabled, cert_path, key_path, ca_path


def connect_server(host, port, ssl_enabled, cert_path, key_path, ca_path):
    """Connect to the server, optionally using SSL verification"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    if ssl_enabled:
        print(f"[INFO] SSL enabled — verifying server using {ca_path}")
        try:
            context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH)
            context.load_verify_locations(cafile=ca_path)
            context.check_hostname = False  # disable hostname check for local IP
            context.verify_mode = ssl.CERT_REQUIRED
            wrapped_sock = context.wrap_socket(sock, server_hostname=host)
            wrapped_sock.connect((host, port))
            print("[INFO] SSL handshake successful — certificate verified ✅")
            return wrapped_sock
        except Exception as e:
            print(f"[ERROR] SSL connection failed: {e}")
            sys.exit(1)
    else:
        print(f"[INFO] Connecting via plain TCP to {host}:{port}")
        sock.connect((host, port))
        return sock


def main():
    host, port, ssl_enabled, cert_path, key_path, ca_path = load_config()
    with connect_server(host, port, ssl_enabled, cert_path, key_path, ca_path) as s:
        print("Connected to server.\nType something to search (or 'quit' to exit):")

        while True:
            msg = input("> ").strip()
            if msg.lower() == "quit":
                break
            s.sendall(msg.encode())
            response = s.recv(1024).decode()
            print("Response:", response)


if __name__ == "__main__":
    main()

