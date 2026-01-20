import os
import subprocess
from glob import glob
import csv

BENCH_DIR = "benchmarks"


def test_multi_client_produces_csvs():
    """Run multi_client.py and check for valid CSV output."""
    # Clean previous results
    for f in glob(f"{BENCH_DIR}/client_*.csv"):
        os.remove(f)

    # Run benchmark
    subprocess.run(["python3", "multi_client.py"], check=True)

    files = glob(f"{BENCH_DIR}/client_*.csv")
    assert files, "Expected client CSV files, found none."

    with open(files[0]) as f:
        reader = csv.reader(f)
        header = next(reader)
        assert header == ["timestamp", "client_id", "message", "latency_ms",
                          "response"]
