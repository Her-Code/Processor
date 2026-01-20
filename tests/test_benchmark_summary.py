# import io
# import sys
# from benchmark_summary import summarize

# def test_benchmark_summary_output(capsys):
#     """Ensure benchmark_summary.py prints summary stats."""
#     summarize()
#     captured = capsys.readouterr()
#     assert "Client ID" in captured.out
#     assert "Average" in captured.out

import os
import io
import sys
from benchmark_summary import summarize, BENCH_DIR

def test_benchmark_summary_output(capsys):
    """Ensure benchmark_summary.py prints summary stats and generates plot."""
    summarize()
    captured = capsys.readouterr()

    # Basic console output checks
    assert "CLIENT" in captured.out
    assert "AVG LATENCY" in captured.out
    assert "Overall statistics" in captured.out

    # Check for generated latency distribution plot
    img_path = os.path.join(BENCH_DIR, "latency_distribution.png")
    assert os.path.exists(img_path), "Plot image not created"
    assert os.path.getsize(img_path) > 0, "Plot image is empty"

    print(f"[TEST] ✅ Verified: {img_path} exists and has non-zero size.")
