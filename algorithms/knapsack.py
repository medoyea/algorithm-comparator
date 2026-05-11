from itertools import combinations


def dp_knapsack(weights, values, capacity):
    """
    Dynamic Programming solution - EXACT.

    Builds a 2D table where dp[i][w] = max value using first i items
    with weight limit w.

    Time: O(n * W), Space: O(n * W)
    """
    n = len(weights)
    # Create a table of zeros: (n+1) rows, (capacity+1) columns
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        for w in range(capacity + 1):
            # Option 1: skip item i
            dp[i][w] = dp[i - 1][w]
            # Option 2: take item i (only if it fits)
            if weights[i - 1] <= w:
                take = dp[i - 1][w - weights[i - 1]] + values[i - 1]
                if take > dp[i][w]:
                    dp[i][w] = take

    return dp[n][capacity]


def brute_force_knapsack(weights, values, capacity):
    """
    Brute Force - EXACT.

    Tries every possible subset of items and picks the best one.
    Only feasible for small n (n <= 20) because it's O(2^n).
    """
    n = len(weights)
    best_value = 0

    # Try all subsets of items (2^n subsets total)
    for r in range(n + 1):
        for combo in combinations(range(n), r):
            total_weight = sum(weights[i] for i in combo)
            total_value = sum(values[i] for i in combo)
            if total_weight <= capacity and total_value > best_value:
                best_value = total_value

    return best_value


def greedy_by_value(weights, values, capacity):
    """
    Greedy Approximation: pick items in order of highest value first.
    NOT guaranteed to be optimal, but fast: O(n log n)
    """
    # Sort items by value descending
    items = sorted(zip(values, weights), reverse=True)
    total_value = 0
    remaining = capacity

    for v, w in items:
        if w <= remaining:
            total_value += v
            remaining -= w

    return total_value


def greedy_by_weight(weights, values, capacity):
    """
    Greedy Approximation: pick lightest items first.
    Fills knapsack with as many items as possible (ignores value).
    """
    # Sort by weight ascending
    items = sorted(zip(weights, values))
    total_value = 0
    remaining = capacity

    for w, v in items:
        if w <= remaining:
            total_value += v
            remaining -= w

    return total_value


def greedy_by_ratio(weights, values, capacity):
    """
    Greedy Approximation: pick items with highest value/weight ratio first.
    This is the classic fractional knapsack heuristic applied to 0/1 knapsack.
    Often gives the best greedy result among the three.
    """
    # Compute ratio for each item, sort descending
    items = sorted(
        zip(values, weights),
        key=lambda x: x[0] / x[1] if x[1] > 0 else 0,
        reverse=True
    )
    total_value = 0
    remaining = capacity

    for v, w in items:
        if w <= remaining:
            total_value += v
            remaining -= w

    return total_value
