from fpdf import FPDF
import os
import pandas as pd
from benchmarking.metrics import compute_statistics


class BenchmarkReport(FPDF):
    """Simple PDF report class extending FPDF."""

    def header(self):
        """Page header on every page."""
        self.set_font("Helvetica", "B", 12)
        self.cell(0, 10, "Optimization Algorithm Comparator - Benchmark Report", align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def footer(self):
        """Page number at the bottom."""
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.cell(0, 10, f"Page {self.page_no()}", align="C")


def generate_pdf_report(df, problem_type, settings, chart_paths, output_path):
    """
    Generate a PDF report from benchmark results.

    df: DataFrame with all benchmark results
    problem_type: string like "Knapsack", "Sorting", etc.
    settings: dict with benchmark settings (sizes, trials, etc.)
    chart_paths: list of PNG file paths to embed in the report
    output_path: where to save the PDF

    Returns: path to the saved PDF
    """
    pdf = BenchmarkReport()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # ---- Title Section ----
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, f"Problem Type: {problem_type}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    # ---- Settings Summary ----
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Benchmark Settings", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)

    for key, val in settings.items():
        pdf.cell(0, 6, f"  {key}: {val}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # ---- Algorithms Tested ----
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Algorithms Tested", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)

    algorithms = df["algorithm"].unique()
    for algo in algorithms:
        pdf.cell(0, 6, f"  - {algo}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # ---- Results Summary Table ----
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Results Summary (Mean Runtime per Algorithm)", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)

    # Table header
    pdf.set_fill_color(200, 200, 200)
    pdf.cell(60, 7, "Algorithm", border=1, fill=True)
    pdf.cell(35, 7, "Mean Runtime (ms)", border=1, fill=True)
    pdf.cell(35, 7, "Std Dev (ms)", border=1, fill=True)
    pdf.cell(35, 7, "Mean Memory (MB)", border=1, fill=True)
    if "approx_ratio" in df.columns and df["approx_ratio"].notna().any():
        pdf.cell(30, 7, "Mean Approx Ratio", border=1, fill=True)
    pdf.ln()

    # One row per algorithm
    for algo in algorithms:
        sub = df[df["algorithm"] == algo]
        mean_rt, std_rt, _, _ = compute_statistics(sub["runtime_ms"].tolist())
        mean_mem, _, _, _ = compute_statistics(sub["memory_mb"].tolist())

        pdf.cell(60, 6, algo[:30], border=1)
        pdf.cell(35, 6, f"{mean_rt:.3f}", border=1)
        pdf.cell(35, 6, f"{std_rt:.3f}", border=1)
        pdf.cell(35, 6, f"{mean_mem:.4f}", border=1)

        if "approx_ratio" in df.columns and df["approx_ratio"].notna().any():
            ratios = sub["approx_ratio"].dropna().tolist()
            mean_ratio = sum(ratios) / len(ratios) if ratios else 0
            pdf.cell(30, 6, f"{mean_ratio:.4f}", border=1)

        pdf.ln()

    pdf.ln(6)

    # ---- Embed Charts ----
    if chart_paths:
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, "Charts", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(2)

        for chart_path in chart_paths:
            if os.path.exists(chart_path):
                # Fit chart to page width with some margin
                pdf.image(chart_path, x=10, w=190)
                pdf.ln(4)

    # ---- Key Findings ----
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Key Findings", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)

    # Find fastest algorithm
    mean_runtimes = {}
    for algo in algorithms:
        sub = df[df["algorithm"] == algo]
        mean_runtimes[algo], _, _, _ = compute_statistics(sub["runtime_ms"].tolist())

    fastest = min(mean_runtimes, key=mean_runtimes.get)
    slowest = max(mean_runtimes, key=mean_runtimes.get)

    pdf.cell(0, 6, f"  - Fastest algorithm: {fastest} ({mean_runtimes[fastest]:.3f} ms avg)", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"  - Slowest algorithm: {slowest} ({mean_runtimes[slowest]:.3f} ms avg)", new_x="LMARGIN", new_y="NEXT")

    # Approximation quality (only for knapsack)
    if "approx_ratio" in df.columns and df["approx_ratio"].notna().any():
        pdf.ln(2)
        pdf.cell(0, 6, "  Approximation Quality:", new_x="LMARGIN", new_y="NEXT")
        for algo in algorithms:
            sub = df[(df["algorithm"] == algo) & df["approx_ratio"].notna()]
            if not sub.empty:
                ratios = sub["approx_ratio"].tolist()
                mean_ratio = sum(ratios) / len(ratios)
                pdf.cell(0, 6, f"    {algo}: {mean_ratio:.4f} avg ratio (1.0 = optimal)", new_x="LMARGIN", new_y="NEXT")

    # Save the PDF
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    pdf.output(output_path)
    return output_path
