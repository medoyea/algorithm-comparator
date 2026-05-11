"""
metrics.py
----------
Utilities for measuring runtime and memory usage.

We wrap algorithm calls to measure:
  - runtime in milliseconds
  - peak memory usage in MB (using tracemalloc)
"""

import time
import tracemalloc


def measure_runtime_and_memory(func, *args):
    """
    Run a function and measure how long it takes and how much memory it uses.

    Returns: (result, runtime_ms, memory_mb)
      - result: whatever the function returns
      - runtime_ms: execution time in milliseconds
      - memory_mb: peak memory used in megabytes
    """
    # Start memory tracking
    tracemalloc.start()

    start_time = time.perf_counter()
    result = func(*args)
    end_time = time.perf_counter()

    # Get peak memory in bytes, convert to MB
    _, peak_memory_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    runtime_ms = (end_time - start_time) * 1000
    memory_mb = peak_memory_bytes / (1024 * 1024)

    return result, runtime_ms, memory_mb


def compute_approx_ratio(approx_value, optimal_value):
    """
    Compute how close an approximation is to the optimal solution.

    approx_ratio = approx_value / optimal_value

    A ratio of 1.0 means perfect. Values closer to 1.0 are better.
    For maximization problems (like knapsack), ratio <= 1.0.
    """
    if optimal_value == 0:
        return 1.0  # Avoid division by zero; both are 0
    return approx_value / optimal_value


def compute_statistics(values):
    """
    Compute mean and standard deviation for a list of numbers.
    Also compute 95% confidence interval (mean ± 1.96 * std / sqrt(n)).

    Returns: (mean, std, ci_lower, ci_upper)
    """
    import numpy as np

    if len(values) == 0:
        return 0, 0, 0, 0

    arr = np.array(values)
    mean = np.mean(arr)
    std = np.std(arr, ddof=1) if len(arr) > 1 else 0
    n = len(arr)

    # 95% confidence interval
    margin = 1.96 * std / np.sqrt(n) if n > 1 else 0
    ci_lower = mean - margin
    ci_upper = mean + margin

    return float(mean), float(std), float(ci_lower), float(ci_upper)
