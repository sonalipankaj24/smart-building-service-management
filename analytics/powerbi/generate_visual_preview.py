"""
Generates real Matplotlib visual charts from the 1,250-row synthetic CSV
for inclusion in Power BI preview documentation and the final presentation.
Note: Explicitly labeled as Matplotlib data previews of the Power BI import dataset.
"""

import os
import tempfile
from pathlib import Path
import pandas as pd

os.environ.setdefault("MPLCONFIGDIR", tempfile.mkdtemp(prefix="mpl_"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT_DIR = Path(__file__).resolve().parents[2]
CSV_PATH = ROOT_DIR / "analytics" / "dataset" / "maintenance_requests_synthetic.csv"
OUT_DIR = ROOT_DIR / "screenshots"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def main() -> None:
    df = pd.read_csv(CSV_PATH)
    df["year_month"] = df["submission_timestamp"].str.slice(0, 7)

    plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "ggplot")
    fig, axes = plt.subplots(2, 2, figsize=(13, 8.5), dpi=150)
    fig.suptitle(
        "SBSM Portfolio Analytics Preview (1,250 Synthetic Records | Dec 2025 – Dec 2026)",
        fontsize=14,
        fontweight="bold",
        color="#0F172A",
    )

    # 1. SLA Compliance % by Priority
    closed = df[df["ticket_group"] == "Closed"]
    order = ["Critical", "High", "Medium", "Low"]
    sla_by_p = (closed.groupby("priority")["sla_met_flag"].mean() * 100).reindex(order)
    colors_p = ["#DC2626", "#EA580C", "#D97706", "#2563EB"]
    bars = axes[0, 0].bar(sla_by_p.index, sla_by_p.values, color=colors_p, width=0.55)
    axes[0, 0].axhline(90, color="#10B981", linestyle="--", linewidth=1.5, label="90% Target")
    axes[0, 0].set_ylim(0, 108)
    axes[0, 0].set_title("SLA Compliance % by Priority", fontweight="bold")
    axes[0, 0].set_ylabel("Compliance (%)")
    axes[0, 0].legend(loc="lower right")
    for b in bars:
        axes[0, 0].text(b.get_x() + b.get_width() / 2, b.get_height() + 1.5, f"{b.get_height():.1f}%", ha="center", fontsize=9, fontweight="bold")

    # 2. Building-wise Volume (Total vs Open)
    bld_tot = df.groupby("building_name")["ticket_id"].count().sort_values(ascending=False)
    bld_open = df[df["ticket_group"] == "Open"].groupby("building_name")["ticket_id"].count().reindex(bld_tot.index).fillna(0)
    x = range(len(bld_tot))
    axes[0, 1].bar([i - 0.18 for i in x], bld_tot.values, width=0.35, color="#2563EB", label="Total Requests")
    axes[0, 1].bar([i + 0.18 for i in x], bld_open.values, width=0.35, color="#F59E0B", label="Open Backlog")
    axes[0, 1].set_xticks(list(x))
    axes[0, 1].set_xticklabels([n.replace(" Corporate ", "\n").replace(" Innovation ", "\n") for n in bld_tot.index], fontsize=8.5)
    axes[0, 1].set_title("Building-Wise Volume vs. Open Backlog", fontweight="bold")
    axes[0, 1].set_ylabel("Ticket Count")
    axes[0, 1].legend()

    # 3. Category-wise Volume
    cat_cnt = df.groupby("category_name")["ticket_id"].count().sort_values(ascending=True)
    axes[1, 0].barh(cat_cnt.index, cat_cnt.values, color="#4F46E5")
    axes[1, 0].set_title("Requests by Issue Category", fontweight="bold")
    axes[1, 0].set_xlabel("Ticket Count")
    for idx, val in enumerate(cat_cnt.values):
        axes[1, 0].text(val + 4, idx, str(val), va="center", fontsize=8.5, fontweight="bold")
    axes[1, 0].set_xlim(0, cat_cnt.max() * 1.15)

    # 4. Monthly Volume Trend
    monthly = df.groupby("year_month")["ticket_id"].count().sort_index()
    axes[1, 1].plot(monthly.index, monthly.values, marker="o", color="#0EA5E9", linewidth=2.5)
    axes[1, 1].fill_between(monthly.index, monthly.values, color="#0EA5E9", alpha=0.12)
    axes[1, 1].set_title("Monthly Maintenance Request Trend", fontweight="bold")
    axes[1, 1].set_ylabel("Requests")
    axes[1, 1].tick_params(axis="x", rotation=45, labelsize=8)

    plt.tight_layout(rect=[0, 0, 1, 0.95])
    out_file = OUT_DIR / "analytics_dashboard_preview.png"
    plt.savefig(out_file)
    plt.close()
    print(f"Saved visual analytics preview: {out_file}")


if __name__ == "__main__":
    main()
