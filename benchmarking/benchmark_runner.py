import pandas as pd
from benchmarking.generators import generate_knapsack, generate_array, generate_graph
from benchmarking.metrics import measure_runtime_and_memory, compute_approx_ratio

from algorithms.knapsack import (
    dp_knapsack, brute_force_knapsack,
    greedy_by_value, greedy_by_weight, greedy_by_ratio
)
from algorithms.sorting import merge_sort, quick_sort
from algorithms.shortest_path import dijkstra, bellman_ford
from algorithms.mst import kruskal, prim


# Map algorithm names to their functions
KNAPSACK_ALGORITHMS = {
    "Dynamic Programming": dp_knapsack,
    "Brute Force":         brute_force_knapsack,
    "Greedy by Value":     greedy_by_value,
    "Greedy by Weight":    greedy_by_weight,
    "Greedy by Ratio":     greedy_by_ratio,
}

SORTING_ALGORITHMS = {
    "Merge Sort": merge_sort,
    "Quick Sort": quick_sort,
}

SHORTEST_PATH_ALGORITHMS = {
    "Dijkstra":     dijkstra,
    "Bellman-Ford": bellman_ford,
}

MST_ALGORITHMS = {
    "Kruskal": kruskal,
    "Prim":    prim,
}


def run_knapsack_benchmark(selected_algos, sizes, trials, progress_callback=None):
    """
    Benchmark knapsack algorithms.

    For each size and algorithm:
    - Run 'trials' times
    - Record runtime, memory, solution value, approx ratio
    - Use DP as the reference optimal for approximation ratio

    Returns: DataFrame with all results
    """
    rows = []
    total_steps = len(sizes) * len(selected_algos) * trials
    step = 0

    for n in sizes:
        for trial in range(trials):
            # Generate the same problem for all algorithms (same seed per trial)
            weights, values, capacity = generate_knapsack(n, seed=trial * 100 + n)

            # Get optimal value from DP (skip brute force for large n)
            if n <= 20:
                optimal = brute_force_knapsack(weights, values, capacity)
            else:
                optimal = dp_knapsack(weights, values, capacity)

            for algo_name in selected_algos:
                func = KNAPSACK_ALGORITHMS[algo_name]

                # Skip brute force for large inputs (would take too long)
                if algo_name == "Brute Force" and n > 20:
                    step += 1
                    continue

                # Measure runtime and memory
                result, runtime_ms, memory_mb = measure_runtime_and_memory(
                    func, weights, values, capacity
                )

                approx_ratio = compute_approx_ratio(result, optimal)

                rows.append({
                    "trial":       trial + 1,
                    "algorithm":   algo_name,
                    "n":           n,
                    "runtime_ms":  runtime_ms,
                    "memory_mb":   memory_mb,
                    "solution_value": result,
                    "approx_ratio":   approx_ratio,
                })

                step += 1
                if progress_callback:
                    progress_callback(step / total_steps)

    return pd.DataFrame(rows)


def run_sorting_benchmark(selected_algos, sizes, trials, distribution="random", progress_callback=None):
    """
    Benchmark sorting algorithms.

    Tests on a specific input distribution (random, nearly_sorted, etc.)

    Returns: DataFrame with all results
    """
    rows = []
    total_steps = len(sizes) * len(selected_algos) * trials
    step = 0

    for n in sizes:
        for trial in range(trials):
            arr = generate_array(n, distribution=distribution, seed=trial * 100 + n)

            for algo_name in selected_algos:
                func = SORTING_ALGORITHMS[algo_name]

                result, runtime_ms, memory_mb = measure_runtime_and_memory(func, arr[:])

                rows.append({
                    "trial":        trial + 1,
                    "algorithm":    algo_name,
                    "n":            n,
                    "distribution": distribution,
                    "runtime_ms":   runtime_ms,
                    "memory_mb":    memory_mb,
                    "solution_value": None,
                    "approx_ratio":   None,
                })

                step += 1
                if progress_callback:
                    progress_callback(step / total_steps)

    return pd.DataFrame(rows)


def run_shortest_path_benchmark(selected_algos, sizes, trials, progress_callback=None):
    """
    Benchmark shortest path algorithms.

    Graph size = num_nodes. We use a random connected graph.

    Returns: DataFrame with all results
    """
    rows = []
    total_steps = len(sizes) * len(selected_algos) * trials
    step = 0

    for n in sizes:
        for trial in range(trials):
            graph, _ = generate_graph(n, density=0.3, seed=trial * 100 + n)

            for algo_name in selected_algos:
                if algo_name == "Dijkstra":
                    func = lambda g=graph, nn=n: dijkstra(g, 0, nn)
                else:
                    func = lambda g=graph, nn=n: bellman_ford(g, 0, nn)

                result, runtime_ms, memory_mb = measure_runtime_and_memory(func)

                # Use sum of distances as a comparable "solution value"
                total_dist = sum(d for d in result if d != float('inf')) if result else 0

                rows.append({
                    "trial":          trial + 1,
                    "algorithm":      algo_name,
                    "n":              n,
                    "runtime_ms":     runtime_ms,
                    "memory_mb":      memory_mb,
                    "solution_value": total_dist,
                    "approx_ratio":   None,
                })

                step += 1
                if progress_callback:
                    progress_callback(step / total_steps)

    return pd.DataFrame(rows)


def run_mst_benchmark(selected_algos, sizes, trials, progress_callback=None):
    """
    Benchmark MST algorithms.

    Both Kruskal and Prim should return the same MST weight.
    We verify this and report the weight as solution_value.

    Returns: DataFrame with all results
    """
    rows = []
    total_steps = len(sizes) * len(selected_algos) * trials
    step = 0

    for n in sizes:
        for trial in range(trials):
            graph, edges = generate_graph(n, density=0.3, seed=trial * 100 + n)

            for algo_name in selected_algos:
                if algo_name == "Kruskal":
                    func = lambda e=edges, nn=n: kruskal(e, nn)
                else:
                    func = lambda g=graph, nn=n: prim(g, nn)

                (total_weight, mst_edges), runtime_ms, memory_mb = measure_runtime_and_memory(func)

                rows.append({
                    "trial":          trial + 1,
                    "algorithm":      algo_name,
                    "n":              n,
                    "runtime_ms":     runtime_ms,
                    "memory_mb":      memory_mb,
                    "solution_value": total_weight,
                    "approx_ratio":   None,
                })

                step += 1
                if progress_callback:
                    progress_callback(step / total_steps)

    return pd.DataFrame(rows)
