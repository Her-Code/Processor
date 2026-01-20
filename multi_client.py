import concurrent.futures
import os
import random
import time
import argparse
from client_test import auto_client

def run_client(client_id: int, num_messages: int, delay_min: float, delay_max: float):
    """Wrapper to run a single client instance and catch any exceptions."""
    try:
        print(f"[Launcher] Starting client #{client_id}")
        auto_client(client_id, num_messages, delay_min, delay_max)
    except Exception as e:
        print(f"[ERROR] Client #{client_id} failed: {e}")

def main():
    parser = argparse.ArgumentParser(description="Launch multiple concurrent TCP clients for load testing")
    parser.add_argument("--clients", type=int, default=10, help="Number of concurrent clients to launch")
    parser.add_argument("--messages", type=int, default=3, help="Number of messages per client")
    parser.add_argument("--delay-min", type=float, default=0.5, help="Minimum delay between messages (seconds)")
    parser.add_argument("--delay-max", type=float, default=1.5, help="Maximum delay between messages (seconds)")
    parser.add_argument("--threads", action="store_true", help="Use threads instead of processes (default: processes)")

    args = parser.parse_args()

    start_time = time.perf_counter()

    print(f"\n🚀 Launching {args.clients} clients "
          f"({args.messages} messages each) using {'threads' if args.threads else 'processes'}...\n")

    executor_class = (
        concurrent.futures.ThreadPoolExecutor if args.threads else concurrent.futures.ProcessPoolExecutor
    )

    with executor_class(max_workers=args.clients) as executor:
        futures = [
            executor.submit(
                run_client,
                client_id,
                args.messages,
                args.delay_min,
                args.delay_max
            )
            for client_id in range(1, args.clients + 1)
        ]
        for f in concurrent.futures.as_completed(futures):
            f.result()  # propagate exceptions

    elapsed = time.perf_counter() - start_time
    print(f"\n✅ All clients completed in {elapsed:.2f} seconds.")

if __name__ == "__main__":
    main()
