import random
import numpy as np


def generate_knapsack(n, capacity_factor=0.5, seed=None):
    if seed is not None:
        random.seed(seed)

    weights = [random.randint(1, 20) for _ in range(n)]
    values = [random.randint(1, 100) for _ in range(n)]
    capacity = int(capacity_factor * sum(weights))

    return weights, values, capacity


def generate_array(n, distribution="random", seed=None):
    if seed is not None:
        np.random.seed(seed)

    if distribution == "random":
        return list(np.random.randint(0, n * 10, size=n))

    elif distribution == "nearly_sorted":
        arr = list(range(n))
        # Randomly swap ~10% of elements
        num_swaps = max(1, n // 10)
        for _ in range(num_swaps):
            i, j = random.randint(0, n - 1), random.randint(0, n - 1)
            arr[i], arr[j] = arr[j], arr[i]
        return arr

    elif distribution == "reverse":
        return list(range(n, 0, -1))

    elif distribution == "duplicates":
        return list(np.random.choice([1, 2, 3, 4, 5], size=n))

    else:
        return list(np.random.randint(0, n * 10, size=n))


def generate_graph(num_nodes, density=0.3, weight_range=(1, 20), seed=None):
    if seed is not None:
        random.seed(seed)

    graph = [[] for _ in range(num_nodes)]
    edges = []

    # First, build a spanning tree to ensure connectivity
    nodes = list(range(num_nodes))
    random.shuffle(nodes)
    for i in range(1, num_nodes):
        u = nodes[i - 1]
        v = nodes[i]
        w = random.randint(*weight_range)
        graph[u].append((v, w))
        graph[v].append((u, w))
        edges.append((u, v, w))

    # Add extra edges based on density
    max_extra = int(density * num_nodes * (num_nodes - 1) / 2)
    added = 0
    for u in range(num_nodes):
        for v in range(u + 1, num_nodes):
            if added >= max_extra:
                break
            # Check if edge already exists
            existing = {nb for nb, _ in graph[u]}
            if v not in existing and random.random() < density:
                w = random.randint(*weight_range)
                graph[u].append((v, w))
                graph[v].append((u, w))
                edges.append((u, v, w))
                added += 1

    return graph, edges
