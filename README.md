# Optimization Algorithm Comparator
# Mohamed Hassanein | Shady Mohammed | Jana Amr | Yehia Haitham

A benchmarking and analysis platform that compares classic optimization algorithms across multiple problem types, measuring runtime, memory usage, and solution quality.

---

## Features
 
- **4 Problem Types**: Knapsack, Sorting, Shortest Path, Minimum Spanning Tree
- **10+ Algorithms** implemented from scratch in clean Python
- **Automatic Benchmarking**: run multiple trials, compute mean/std/confidence intervals
- **Charts**: runtime, memory, and approximation ratio visualizations
- **Export**: download results as CSV or PDF report

---

## Folder Structure

```
project/
│
├── app.py                        # Main Streamlit dashboard
│
├── algorithms/
│   ├── knapsack.py               # DP, Brute Force, 3 Greedy variants
│   ├── sorting.py                # Merge Sort, Quick Sort
│   ├── shortest_path.py          # Dijkstra, Bellman-Ford
│   └── mst.py                    # Kruskal, Prim
│
├── benchmarking/
│   ├── benchmark_runner.py       # Runs experiments, collects results
│   ├── metrics.py                # Runtime/memory measurement, stats
│   └── generators.py             # Random input generators
│
├── reports/
│   └── report_generator.py       # PDF report generation
│
├── results/                      # Output folder (CSV + PDF saved here)
│
├── requirements.txt
└── README.md
```

---

## Installation & Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the streamlit app

```bash
streamlit run app.py
```

---

## What Gets Measured

| Metric | Unit | How |
|--------|------|-----|
| Runtime | milliseconds | `time.perf_counter()` |
| Memory | megabytes | `tracemalloc` |
| Approx Ratio | 0.0–1.0 | solution / optimal |

Each metric is averaged over multiple trials, with 95% confidence intervals shown on charts.

---

## Example CSV Output

```
trial,algorithm,n,runtime_ms,memory_mb,solution_value,approx_ratio
1,Dynamic Programming,10,0.142,0.0012,187,1.0
1,Greedy by Ratio,10,0.021,0.0003,180,0.963
1,Greedy by Value,10,0.018,0.0003,172,0.920
2,Dynamic Programming,10,0.138,0.0011,191,1.0
...
```

---

## 📸 Screenshots

![Screenshot 1](screenshots/ss1.jpeg)
![Screenshot 2](screenshots/ss2.jpeg)
![Screenshot 3](screenshots/ss3.jpeg)


