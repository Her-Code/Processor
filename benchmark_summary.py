# import os
# import csv
# import statistics
# from glob import glob
# from datetime import datetime

# try:
#     import matplotlib.pyplot as plt
#     HAS_MPL = True
# except ImportError:
#     HAS_MPL = False

# BENCH_DIR = "benchmarks"

# def parse_csv(path):
#     """Parse a single client benchmark CSV."""
#     latencies = []
#     with open(path, newline="") as f:
#         reader = csv.DictReader(f)
#         for row in reader:
#             try:
#                 latencies.append(float(row["latency_ms"]))
#             except (ValueError, KeyError):
#                 continue
#     return latencies


# def summarize():
#     """Compute and display per-client and global latency statistics."""
#     csv_files = sorted(glob(os.path.join(BENCH_DIR, "client_*.csv")))
#     if not csv_files:
#         print(f"[ERROR] No benchmark CSVs found in {BENCH_DIR}/")
#         return

#     print(f"\n📊 Found {len(csv_files)} client benchmark files.\n")

#     summary_data = []
#     all_latencies = []

#     for csv_path in csv_files:
#         client_id = os.path.basename(csv_path).split("_")[1].split(".")[0]
#         latencies = parse_csv(csv_path)
#         if not latencies:
#             continue
#         avg = statistics.mean(latencies)
#         mn = min(latencies)
#         mx = max(latencies)
#         summary_data.append((client_id, avg, mn, mx, len(latencies)))
#         all_latencies.extend(latencies)

#     # Display per-client summary
#     print("CLIENT | MESSAGES | AVG LATENCY (ms) | MIN (ms) | MAX (ms)")
#     print("-" * 55)
#     for client_id, avg, mn, mx, count in summary_data:
#         print(f"{client_id:>6} | {count:>8} | {avg:>16.2f} | {mn:>8.2f} | {mx:>8.2f}")

#     # Global summary
#     print("\n🧮 Overall statistics:")
#     print(f"  Total messages: {len(all_latencies)}")
#     print(f"  Average latency: {statistics.mean(all_latencies):.2f} ms")
#     print(f"  Min latency: {min(all_latencies):.2f} ms")
#     print(f"  Max latency: {max(all_latencies):.2f} ms")
#     print(f"  Std deviation: {statistics.stdev(all_latencies):.2f} ms\n")

#     # Optional plot
#     if HAS_MPL:
#         plt.figure(figsize=(8, 5))
#         plt.hist(all_latencies, bins=20, edgecolor="black", alpha=0.7)
#         plt.title("Latency Distribution (ms)")
#         plt.xlabel("Latency (ms)")
#         plt.ylabel("Frequency")
#         plt.grid(True, linestyle="--", alpha=0.5)
#         plt.tight_layout()
#         plt.show()
#     else:
#         print("(Tip: install matplotlib to visualize latency distribution)")


# if __name__ == "__main__":
#     start = datetime.now()
#     summarize()
#     print(f"✅ Completed benchmark summary in {(datetime.now() - start).total_seconds():.2f}s.")

import os
import csv
import statistics
import sys
from glob import glob
from datetime import datetime

try:
    import matplotlib.pyplot as plt
    HAS_MPL = True
except ImportError:
    HAS_MPL = False

BENCH_DIR = "benchmarks"


def parse_csv(path):
    """Parse a single client benchmark CSV."""
    latencies = []
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                latencies.append(float(row["latency_ms"]))
            except (ValueError, KeyError):
                continue
    return latencies


def summarize():
    """Compute and display per-client and global latency statistics."""
    csv_files = sorted(glob(os.path.join(BENCH_DIR, "client_*.csv")))
    if not csv_files:
        print(f"[ERROR] No benchmark CSVs found in {BENCH_DIR}/")
        return

    print(f"\n📊 Found {len(csv_files)} client benchmark files.\n")

    summary_data = []
    all_latencies = []

    for csv_path in csv_files:
        client_id = os.path.basename(csv_path).split("_")[1].split(".")[0]
        latencies = parse_csv(csv_path)
        if not latencies:
            continue
        avg = statistics.mean(latencies)
        mn = min(latencies)
        mx = max(latencies)
        summary_data.append((client_id, avg, mn, mx, len(latencies)))
        all_latencies.extend(latencies)

    # Display per-client summary
    print("CLIENT | MESSAGES | AVG LATENCY (ms) | MIN (ms) | MAX (ms)")
    print("-" * 55)
    for client_id, avg, mn, mx, count in summary_data:
        print(f"{client_id:>6} | {count:>8} | {avg:>16.2f} | {mn:>8.2f} | {mx:>8.2f}")

    # Global summary
    print("\n🧮 Overall statistics:")
    print(f"  Total messages: {len(all_latencies)}")
    print(f"  Average latency: {statistics.mean(all_latencies):.2f} ms")
    print(f"  Min latency: {min(all_latencies):.2f} ms")
    print(f"  Max latency: {max(all_latencies):.2f} ms")
    print(f"  Std deviation: {statistics.stdev(all_latencies):.2f} ms\n")

    # Detect if running under pytest
    under_pytest = any("pytest" in arg for arg in sys.argv)

    # Optional plot
    if HAS_MPL:
        plt.figure(figsize=(8, 5))
        plt.hist(all_latencies, bins=20, edgecolor="black", alpha=0.7)
        plt.title("Latency Distribution (ms)")
        plt.xlabel("Latency (ms)")
        plt.ylabel("Frequency")
        plt.grid(True, linestyle="--", alpha=0.5)
        plt.tight_layout()

        output_path = os.path.join(BENCH_DIR, "latency_distribution.png")

        if under_pytest:
            plt.savefig(output_path)
            print(f"🖼️  Saved latency histogram to: {output_path}")
            plt.close()
        else:
            plt.show()
    else:
        print("(Tip: install matplotlib to visualize latency distribution)")


if __name__ == "__main__":
    start = datetime.now()
    summarize()
    print(f"✅ Completed benchmark summary in {(datetime.now() - start).total_seconds():.2f}s.")
