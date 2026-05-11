import os
import io
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")  # Use non-interactive backend for Streamlit
import matplotlib.pyplot as plt

from benchmarking.benchmark_runner import (
    run_knapsack_benchmark,
    run_sorting_benchmark,
    run_shortest_path_benchmark,
    run_mst_benchmark,
    KNAPSACK_ALGORITHMS,
    SORTING_ALGORITHMS,
    SHORTEST_PATH_ALGORITHMS,
    MST_ALGORITHMS,
)
from benchmarking.metrics import compute_statistics
from reports.report_generator import generate_pdf_report

# ---- Page Config ----
st.set_page_config(
    page_title="Algorithm Comparator",
    page_icon="",
    layout="wide"
)

st.title("Optimization Algorithm Comparator")
st.markdown("Compare algorithm performance across runtime, memory usage, and solution quality.")

# ---- Sidebar: Settings ----
st.sidebar.header("Benchmark Settings")

problem_type = st.sidebar.selectbox(
    "Problem Type",
    ["Knapsack", "Sorting", "Shortest Path", "MST (Minimum Spanning Tree)"]
)

# Choose available algorithms based on problem type
if problem_type == "Knapsack":
    available_algos = list(KNAPSACK_ALGORITHMS.keys())
elif problem_type == "Sorting":
    available_algos = list(SORTING_ALGORITHMS.keys())
elif problem_type == "Shortest Path":
    available_algos = list(SHORTEST_PATH_ALGORITHMS.keys())
else:
    available_algos = list(MST_ALGORITHMS.keys())

selected_algos = st.sidebar.multiselect(
    "Select Algorithms",
    available_algos,
    default=available_algos
)

# Input size range
st.sidebar.subheader("Input Size Range")
col1, col2, col3 = st.sidebar.columns(3)
size_min  = col1.number_input("Min", min_value=2, max_value=500, value=5)
size_max  = col2.number_input("Max", min_value=5, max_value=1000, value=50)
size_step = col3.number_input("Step", min_value=1, max_value=100, value=5)

# Number of trials
trials = st.sidebar.number_input(
    "Number of Trials (per size)", min_value=1, max_value=20, value=3
)

# Distribution selector (only for sorting)
distribution = "random"
if problem_type == "Sorting":
    distribution = st.sidebar.selectbox(
        "Array Distribution",
        ["random", "nearly_sorted", "reverse", "duplicates"]
    )

# Run button
run_clicked = st.sidebar.button("▶ Run Benchmark", type="primary", use_container_width=True)


# ---- Helper: Plot Runtime Chart ----
def plot_runtime(df, title):
    """Plot mean runtime vs input size with error bars (95% CI)."""
    fig, ax = plt.subplots(figsize=(9, 5))

    for algo in df["algorithm"].unique():
        sub = df[df["algorithm"] == algo].groupby("n")

        sizes = []
        means = []
        ci_lows = []
        ci_highs = []

        for n, group in sub:
            mean, std, ci_low, ci_high = compute_statistics(group["runtime_ms"].tolist())
            sizes.append(n)
            means.append(mean)
            ci_lows.append(mean - ci_low)
            ci_highs.append(ci_high - mean)

        ax.errorbar(sizes, means, yerr=[ci_lows, ci_highs],
                    label=algo, marker="o", capsize=4, linewidth=2)

    ax.set_xlabel("Input Size (n)", fontsize=12)
    ax.set_ylabel("Runtime (ms)", fontsize=12)
    ax.set_title(title, fontsize=13)
    ax.legend()
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    return fig


def plot_memory(df, title):
    """Plot mean memory usage vs input size."""
    fig, ax = plt.subplots(figsize=(9, 5))

    for algo in df["algorithm"].unique():
        sub = df[df["algorithm"] == algo].groupby("n")
        sizes = [n for n, _ in sub]
        means = [group["memory_mb"].mean() for _, group in sub]
        ax.plot(sizes, means, label=algo, marker="s", linewidth=2)

    ax.set_xlabel("Input Size (n)", fontsize=12)
    ax.set_ylabel("Memory (MB)", fontsize=12)
    ax.set_title(title, fontsize=13)
    ax.legend()
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    return fig


def plot_approx_ratio(df, title):
    """Plot approximation ratio vs input size (only for knapsack)."""
    if "approx_ratio" not in df.columns or df["approx_ratio"].isna().all():
        return None

    fig, ax = plt.subplots(figsize=(9, 5))

    for algo in df["algorithm"].unique():
        sub = df[(df["algorithm"] == algo) & df["approx_ratio"].notna()].groupby("n")
        sizes = [n for n, _ in sub]
        ratios = [group["approx_ratio"].mean() for _, group in sub]
        if sizes:
            ax.plot(sizes, ratios, label=algo, marker="^", linewidth=2)

    ax.axhline(y=1.0, color="black", linestyle="--", alpha=0.5, label="Optimal (1.0)")
    ax.set_xlabel("Input Size (n)", fontsize=12)
    ax.set_ylabel("Approximation Ratio", fontsize=12)
    ax.set_ylim(0, 1.1)
    ax.set_title(title, fontsize=13)
    ax.legend()
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    return fig


def fig_to_bytes(fig):
    """Convert a matplotlib figure to PNG bytes for download."""
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    buf.seek(0)
    return buf.read()


def save_chart_to_disk(fig, filename):
    """Save chart PNG to results/ folder for PDF embedding."""
    os.makedirs("results", exist_ok=True)
    path = os.path.join("results", filename)
    fig.savefig(path, dpi=120, bbox_inches="tight")
    return path


# ---- Main Area: Run and Display Results ----
if run_clicked:
    if not selected_algos:
        st.error("Please select at least one algorithm.")
    else:
        sizes = list(range(int(size_min), int(size_max) + 1, int(size_step)))
        if not sizes:
            st.error("Invalid size range. Please check Min/Max/Step.")
        else:
            # Show progress bar
            progress = st.progress(0, text="Running benchmarks...")

            def update_progress(val):
                progress.progress(min(val, 1.0), text=f"Running... {int(val * 100)}%")

            # Run the appropriate benchmark
            if problem_type == "Knapsack":
                df = run_knapsack_benchmark(selected_algos, sizes, trials, update_progress)
            elif problem_type == "Sorting":
                df = run_sorting_benchmark(selected_algos, sizes, trials, distribution, update_progress)
            elif problem_type == "Shortest Path":
                df = run_shortest_path_benchmark(selected_algos, sizes, trials, update_progress)
            else:
                df = run_mst_benchmark(selected_algos, sizes, trials, update_progress)

            progress.progress(1.0, text="Done!")

            if df.empty:
                st.warning("No results generated. Check your settings (e.g., Brute Force is disabled for n > 20).")
            else:
                st.success(f"Benchmark complete! {len(df)} total runs recorded.")

                # ---- Charts ----
                st.header("Results")

                chart_paths = []

                # Runtime chart
                st.subheader("Runtime Comparison")
                fig_rt = plot_runtime(df, f"{problem_type} — Runtime vs Input Size")
                st.pyplot(fig_rt)
                path_rt = save_chart_to_disk(fig_rt, "runtime_chart.png")
                chart_paths.append(path_rt)

                col_dl1, _ = st.columns([1, 4])
                col_dl1.download_button("⬇ Download Chart (PNG)", fig_to_bytes(fig_rt),
                                         file_name="runtime_chart.png", mime="image/png")

                # Memory chart
                st.subheader("Memory Usage Comparison")
                fig_mem = plot_memory(df, f"{problem_type} — Memory vs Input Size")
                st.pyplot(fig_mem)
                path_mem = save_chart_to_disk(fig_mem, "memory_chart.png")
                chart_paths.append(path_mem)

                col_dl2, _ = st.columns([1, 4])
                col_dl2.download_button("⬇ Download Chart (PNG)", fig_to_bytes(fig_mem),
                                         file_name="memory_chart.png", mime="image/png")

                # Approximation ratio chart (only for knapsack)
                if problem_type == "Knapsack":
                    st.subheader("Approximation Ratio (1.0 = Optimal)")
                    fig_ratio = plot_approx_ratio(df, "Knapsack — Approximation Ratio vs Input Size")
                    if fig_ratio:
                        st.pyplot(fig_ratio)
                        path_ratio = save_chart_to_disk(fig_ratio, "ratio_chart.png")
                        chart_paths.append(path_ratio)

                # ---- Results Table ----
                st.subheader("Raw Results Table")
                st.dataframe(df.style.format({
                    "runtime_ms":  "{:.3f}",
                    "memory_mb":   "{:.4f}",
                    "approx_ratio": lambda x: f"{x:.4f}" if pd.notna(x) else "N/A",
                }), use_container_width=True)

                # ---- Summary Statistics Table ----
                st.subheader("Summary Statistics")
                summary_rows = []
                for algo in df["algorithm"].unique():
                    sub = df[df["algorithm"] == algo]
                    mean_rt, std_rt, ci_low, ci_high = compute_statistics(sub["runtime_ms"].tolist())
                    mean_mem, _, _, _ = compute_statistics(sub["memory_mb"].tolist())
                    row = {
                        "Algorithm":       algo,
                        "Mean Runtime (ms)": f"{mean_rt:.3f}",
                        "Std Dev (ms)":     f"{std_rt:.3f}",
                        "95% CI":           f"[{ci_low:.3f}, {ci_high:.3f}]",
                        "Mean Memory (MB)": f"{mean_mem:.4f}",
                    }
                    if "approx_ratio" in df.columns:
                        ratios = sub["approx_ratio"].dropna().tolist()
                        row["Mean Approx Ratio"] = f"{sum(ratios)/len(ratios):.4f}" if ratios else "N/A"
                    summary_rows.append(row)

                st.table(pd.DataFrame(summary_rows))

                # ---- Downloads ----
                st.subheader("⬇ Export Results")

                # CSV download
                csv_bytes = df.to_csv(index=False).encode("utf-8")
                st.download_button(
                    "Download CSV",
                    csv_bytes,
                    file_name="benchmark_results.csv",
                    mime="text/csv"
                )

                # PDF download
                settings = {
                    "Problem Type": problem_type,
                    "Algorithms":   ", ".join(selected_algos),
                    "Size Range":   f"{size_min} to {size_max} (step {size_step})",
                    "Trials":       trials,
                }
                if problem_type == "Sorting":
                    settings["Distribution"] = distribution

                pdf_path = os.path.join("results", "benchmark_report.pdf")
                generate_pdf_report(df, problem_type, settings, chart_paths, pdf_path)

                with open(pdf_path, "rb") as f:
                    st.download_button(
                        "Download PDF Report",
                        f.read(),
                        file_name="benchmark_report.pdf",
                        mime="application/pdf"
                    )

                # Also save CSV to results folder
                os.makedirs("results", exist_ok=True)
                df.to_csv(os.path.join("results", "benchmark_results.csv"), index=False)
                st.caption("Results also saved to results/ folder.")

else:
    # Instructions when no benchmark is running
    st.info("Configure settings in the sidebar and click **▶ Run Benchmark** to start.")

    st.markdown("""
    ### How to use this tool:
    1. **Select a problem type** (Knapsack, Sorting, Shortest Path, or MST)
    2. **Choose algorithms** to compare
    3. **Set input sizes** — larger sizes take longer but show scaling behavior better
    4. **Set trials** — more trials = more accurate averages
    5. **Click Run Benchmark** and watch the results appear!

    ### What gets measured:
    | Metric | Description |
    |--------|-------------|
    | Runtime (ms) | How long the algorithm takes to run |
    | Memory (MB) | Peak memory used during execution |
    | Approx Ratio | How close the solution is to optimal (1.0 = perfect) |

    ### Notes:
    - **Brute Force Knapsack** is only run for n ≤ 20 (it's exponential time)
    - Error bars on runtime charts show 95% confidence intervals
    - All results are exportable to CSV and PDF
    """)
