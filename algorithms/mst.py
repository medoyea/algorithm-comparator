import heapq


# ---- Union-Find (Disjoint Set Union) for Kruskal ----

def make_sets(n):
    """Initialize n disjoint sets (each node is its own parent)."""
    parent = list(range(n))
    rank = [0] * n
    return parent, rank


def find(parent, x):
    """Find root of x with path compression."""
    if parent[x] != x:
        parent[x] = find(parent, parent[x])
    return parent[x]


def union(parent, rank, x, y):
    """
    Merge the sets containing x and y.
    Returns True if they were in different sets (edge is safe to add).
    """
    rx, ry = find(parent, x), find(parent, y)
    if rx == ry:
        return False  # Same component, adding this edge creates a cycle
    # Union by rank: attach smaller tree under larger
    if rank[rx] < rank[ry]:
        parent[rx] = ry
    elif rank[rx] > rank[ry]:
        parent[ry] = rx
    else:
        parent[ry] = rx
        rank[rx] += 1
    return True


# ---- Kruskal's Algorithm ----

def kruskal(edges, num_nodes):
    """
    Kruskal's Algorithm.

    1. Sort all edges by weight
    2. Add edge if it doesn't create a cycle (use Union-Find)
    3. Stop when we have V-1 edges

    Returns: (total_weight, mst_edges)
    """
    # Sort edges by weight
    sorted_edges = sorted(edges, key=lambda e: e[2])

    parent, rank = make_sets(num_nodes)
    mst_edges = []
    total_weight = 0

    for u, v, weight in sorted_edges:
        if union(parent, rank, u, v):
            mst_edges.append((u, v, weight))
            total_weight += weight
            if len(mst_edges) == num_nodes - 1:
                break  # MST complete

    return total_weight, mst_edges


# ---- Prim's Algorithm ----

def prim(graph, num_nodes):
    """
    Prim's Algorithm.

    Grows the MST one edge at a time from node 0.
    Always picks the cheapest edge connecting a visited to unvisited node.

    graph: adjacency list where graph[u] = [(v, weight), ...]

    Returns: (total_weight, mst_edges)
    """
    visited = [False] * num_nodes
    visited[0] = True

    # Min-heap: (weight, from_node, to_node)
    heap = []
    for v, weight in graph[0]:
        heapq.heappush(heap, (weight, 0, v))

    mst_edges = []
    total_weight = 0

    while heap and len(mst_edges) < num_nodes - 1:
        weight, u, v = heapq.heappop(heap)

        if visited[v]:
            continue  # Skip if already in MST

        visited[v] = True
        mst_edges.append((u, v, weight))
        total_weight += weight

        # Add neighbors of newly added node
        for neighbor, w in graph[v]:
            if not visited[neighbor]:
                heapq.heappush(heap, (w, v, neighbor))

    return total_weight, mst_edges
