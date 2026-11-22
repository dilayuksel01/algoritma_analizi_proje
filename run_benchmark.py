"""
Empirical benchmark driver for the plagiarism detector.

The C++ program (main.cpp) already measures Brute Force vs Efficient timings for
several document sizes in its self-contained --benchmark mode. This script just
runs that mode a few times, parses the markdown timing table it prints to stderr,
takes a trimmed mean per size, and writes the report artifacts:
  - docs/report/benchmark_data.csv
  - docs/report/benchmark_table.md
  - docs/report/figures/benchmark_plot.png / .pdf

This is REPORTING/analysis tooling only - it is not part of the submitted detector.
Build the program first, e.g.:
    g++ -O2 -std=c++17 main.cpp -o plagiarism        (Linux / macOS)
    g++ -O2 -std=c++17 main.cpp -o plagiarism.exe    (Windows / MinGW)
Then run:  python run_benchmark.py
"""
import os
import re
import sys
import subprocess
import tempfile

import matplotlib
matplotlib.use("Agg")  # headless, no display needed
import matplotlib.pyplot as plt

os.environ.setdefault("MPLCONFIGDIR", tempfile.gettempdir())

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPORT_DIR = os.path.join(BASE_DIR, "docs", "report")
FIGURES_DIR = os.path.join(REPORT_DIR, "figures")
os.makedirs(FIGURES_DIR, exist_ok=True)

NUM_RUNS = 7  # repeat --benchmark; per size drop min & max, average the rest

# Locate the compiled executable (built by the user or CMake).
EXE = None
for cand in ("plagiarism.exe", "plagiarism",
             os.path.join("build", "plagiarism.exe"),
             os.path.join("build", "plagiarism"),
             os.path.join("build", "Release", "plagiarism.exe")):
    path = os.path.join(BASE_DIR, cand)
    if os.path.isfile(path):
        EXE = path
        break
if EXE is None:
    sys.exit("Error: compiled 'plagiarism' not found. Build it first:\n"
             "  g++ -O2 -std=c++17 main.cpp -o plagiarism(.exe)")

# main.cpp --benchmark prints a markdown table to stderr, one row per size:
#   |             4 |         10.21 ms |        2.97 ms |         3.44x |
ROW = re.compile(r"\|\s*(\d+)\s*\|\s*([\d.]+)\s*ms\s*\|\s*([\d.]+)\s*ms\s*\|\s*([\d.]+)\s*x\s*\|")

brute_runs = {}  # docs -> [ms, ...]
fast_runs = {}   # docs -> [ms, ...]

print("=" * 60)
print("CMP3005 Plagiarism Detector - Empirical Benchmark")
print(f"Executable : {EXE}")
print(f"Runs       : {NUM_RUNS} (trimmed mean per size)")
print("-" * 60)

for run_idx in range(NUM_RUNS):
    proc = subprocess.run([EXE, "--benchmark"], cwd=BASE_DIR,
                          capture_output=True, text=True)
    output = (proc.stderr or "") + "\n" + (proc.stdout or "")
    rows = ROW.findall(output)
    if not rows:
        print(f"Warning: no benchmark rows parsed on run {run_idx}.")
    for docs, brute, fast, _speedup in rows:
        brute_runs.setdefault(int(docs), []).append(float(brute))
        fast_runs.setdefault(int(docs), []).append(float(fast))

if not brute_runs:
    sys.exit("Error: could not parse any rows from the program's --benchmark output.\n"
             "Make sure main.cpp prints the benchmark table (run: ./plagiarism --benchmark).")


def trimmed_mean(values):
    vals = sorted(values)
    if len(vals) >= 3:
        vals = vals[1:-1]  # drop min and max to reduce noise
    return sum(vals) / len(vals)


results = []
for docs in sorted(brute_runs):
    b = trimmed_mean(brute_runs[docs])
    f = trimmed_mean(fast_runs[docs])
    speedup = b / f if f > 0 else 0.0
    results.append({"docs": docs, "brute_ms": b, "fast_ms": f, "speedup": speedup})
    print(f"Docs: {docs:2d} | Brute Force: {b:6.2f} ms | Efficient: {f:5.2f} ms | Speedup: {speedup:4.2f}x")

print("=" * 60)

# 1. Markdown table
md_path = os.path.join(REPORT_DIR, "benchmark_table.md")
with open(md_path, "w", encoding="utf-8") as f:
    f.write("# Empirical Analysis - Execution Time Comparison\n\n")
    f.write("| Document Count ($D$) | Brute Force Time (ms) | Efficient Time (ms) | Speedup Factor |\n")
    f.write("|:-------------------:|:---------------------:|:-------------------:|:--------------:|\n")
    for r in results:
        f.write(f"| {r['docs']} | {r['brute_ms']:.2f} ms | {r['fast_ms']:.2f} ms | **{r['speedup']:.2f}x** |\n")

# 2. CSV
csv_path = os.path.join(REPORT_DIR, "benchmark_data.csv")
with open(csv_path, "w", encoding="utf-8") as f:
    f.write("documents,brute_force_ms,efficient_ms,speedup\n")
    for r in results:
        f.write(f"{r['docs']},{r['brute_ms']:.3f},{r['fast_ms']:.3f},{r['speedup']:.3f}\n")

print(f"Saved table to: {md_path}")
print(f"Saved CSV to  : {csv_path}")

# 3. Publication-quality plot
docs = [r["docs"] for r in results]
brute = [r["brute_ms"] for r in results]
fast = [r["fast_ms"] for r in results]

plt.figure(figsize=(9, 5.5), dpi=300)
plt.plot(docs, brute, marker="o", linewidth=2.2, color="#D32F2F",
         label="Brute Force (Exhaustive O(Sm · Sd · L))")
plt.plot(docs, fast, marker="s", linewidth=2.2, color="#1976D2",
         label="Efficient (Hashing & Inverted Index)")
plt.title("Empirical Analysis: Brute Force vs. Efficient Hashing Algorithm",
          fontsize=13, fontweight="bold", pad=14)
plt.xlabel("Number of Input Documents (D)", fontsize=11, fontweight="semibold")
plt.ylabel("Execution Time (milliseconds)", fontsize=11, fontweight="semibold")
plt.xticks(docs, [f"{d} docs" for d in docs], fontsize=10)
plt.yticks(fontsize=10)
plt.grid(True, linestyle="--", alpha=0.6)
for d, f_val, r in zip(docs, fast, results):
    plt.annotate(f"{r['speedup']:.1f}x faster", xy=(d, f_val), xytext=(0, -18),
                 textcoords="offset points", ha="center", fontsize=9,
                 fontweight="bold", color="#0D47A1")
plt.legend(frameon=True, facecolor="white", framealpha=0.95, loc="upper left", fontsize=10.5)
plt.tight_layout()

png = os.path.join(FIGURES_DIR, "benchmark_plot.png")
pdf = os.path.join(FIGURES_DIR, "benchmark_plot.pdf")
plt.savefig(png, dpi=300)
plt.savefig(pdf)
plt.close()
print(f"Saved plot to : {png}")
print("Benchmark completed successfully!")
