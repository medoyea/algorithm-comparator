import heapq


def dijkstra(graph, source, num_nodes):
    """
    Dijkstra's Algorithm.

    Uses a min-heap (priority queue) to always process the closest
    unvisited node next. Classic greedy approach.

    Returns: dist[] where dist[v] = shortest distance from source to v
    """
    # Initialize all distances to infinity
    dist = [float('inf')] * num_nodes
    dist[source] = 0

    # Min-heap: (distance, node)
    heap = [(0, source)]

    while heap:
        current_dist, u = heapq.heappop(heap)

        # Skip if we already found a better path
        if current_dist > dist[u]:
            continue

        # Relax all neighbors
        for v, weight in graph[u]:
            new_dist = dist[u] + weight
            if new_dist < dist[v]:
                dist[v] = new_dist
                heapq.heappush(heap, (new_dist, v))

    return dist


def bellman_ford(graph, source, num_nodes):
    """
    Bellman-Ford Algorithm.

    Relaxes ALL edges (V-1) times. Slower than Dijkstra but works
    with negative edge weights.

    Returns: dist[] where dist[v] = shortest distance from source to v,
             or None if a negative cycle is detected.
    """
    dist = [float('inf')] * num_nodes
    dist[source] = 0

    # Build edge list from adjacency list
    edges = []
    for u in range(num_nodes):
        for v, weight in graph[u]:
            edges.append((u, v, weight))

    # Relax edges V-1 times
    for _ in range(num_nodes - 1):
        updated = False
        for u, v, weight in edges:
            if dist[u] != float('inf') and dist[u] + weight < dist[v]:
                dist[v] = dist[u] + weight
                updated = True
        # Early exit if nothing changed
        if not updated:
            break

    # Check for negative cycles (one more relaxation should change nothing)
    for u, v, weight in edges:
        if dist[u] != float('inf') and dist[u] + weight < dist[v]:
            return None  # Negative cycle detected

    return dist
