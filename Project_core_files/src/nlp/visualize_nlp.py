"""
NLP Layer — Visualization Dashboard
=====================================
Generates publication-quality charts from the NLP-processed data to
showcase skill extraction results.

Charts produced (saved to  data/charts/ ):
  1. Top 15 In-Demand Skills           — horizontal bar chart
  2. Skill Category Distribution        — donut chart
  3. Skills per Job Distribution        — histogram
  4. Indeed vs LinkedIn Top Skills      — grouped bar chart
  5. Jobs vs Repos Skill Comparison     — side-by-side horizontal bars
  6. Skill Demand Heatmap by Category   — heatmap grid

Usage
-----
    cd src/nlp
    python visualize_nlp.py                         # auto-discovers latest data
    python visualize_nlp.py --file ../../data/processed_data_20260224_152012.json
"""

import json
import glob
import argparse
import logging
from pathlib import Path
from collections import Counter
from typing import Any, Dict, List

import matplotlib
matplotlib.use("Agg")                     # non-interactive backend (no GUI needed)
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# ─── Colour palette (professional, colour-blind friendly) ────────────────
PALETTE = {
    "primary":     "#2563EB",    # blue
    "secondary":   "#7C3AED",    # violet
    "accent":      "#059669",    # emerald
    "warm":        "#DC2626",    # red
    "orange":      "#EA580C",    # orange
    "slate":       "#475569",    # neutral
    "bg":          "#F8FAFC",    # light background
    "grid":        "#E2E8F0",    # gridlines
}

CATEGORY_COLOURS = {
    "Programming Languages":               "#2563EB",
    "Data Science & ML":                   "#7C3AED",
    "Databases":                           "#059669",
    "Cloud & DevOps":                      "#EA580C",
    "Web Frameworks & Libraries":          "#DC2626",
    "Project Management & Methodologies":  "#D97706",
    "Data Visualization":                  "#0891B2",
    "Web Technologies":                    "#64748B",
    "Messaging & Streaming":              "#6366F1",
    "Testing & QA":                        "#14B8A6",
    "Mobile Development":                  "#F43F5E",
    "Security":                            "#8B5CF6",
    "Soft Skills":                         "#94A3B8",
    "Other":                               "#CBD5E1",
}


# ═══════════════════════════════════════════════════════════════════════════
#  HELPER:  load processed data
# ═══════════════════════════════════════════════════════════════════════════

def load_processed_data(filepath: str = None, data_dir: str = "../../data") -> Dict:
    """Load the latest processed_data_*.json (or a specific file)."""
    if filepath:
        path = Path(filepath)
    else:
        pattern = str(Path(data_dir).resolve() / "processed_data_*.json")
        files = sorted(glob.glob(pattern))
        if not files:
            raise FileNotFoundError(
                f"No processed_data_*.json in {data_dir}. Run data_pipeline.py first."
            )
        path = Path(files[-1])

    logger.info(f"Loading: {path.name}")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# ═══════════════════════════════════════════════════════════════════════════
#  STYLING HELPER
# ═══════════════════════════════════════════════════════════════════════════

def _style_ax(ax: plt.Axes, title: str, xlabel: str = "", ylabel: str = "") -> None:
    """Apply a consistent, clean style to an axes object."""
    ax.set_title(title, fontsize=14, fontweight="bold", pad=12, color="#1E293B")
    if xlabel:
        ax.set_xlabel(xlabel, fontsize=10, color=PALETTE["slate"])
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=10, color=PALETTE["slate"])

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(PALETTE["grid"])
    ax.spines["bottom"].set_color(PALETTE["grid"])
    ax.tick_params(colors=PALETTE["slate"], labelsize=9)
    ax.set_facecolor(PALETTE["bg"])


# ═══════════════════════════════════════════════════════════════════════════
#  CHART 1:  Top 15 In-Demand Skills (horizontal bar)
# ═══════════════════════════════════════════════════════════════════════════

def chart_top_skills(data: Dict, out_dir: Path) -> str:
    """Horizontal bar chart of the top 15 skills from job postings."""
    top = data["job_skill_analysis"]["top_skills"][:15]
    names = [s["display_name"] for s in reversed(top)]
    counts = [s["count"] for s in reversed(top)]
    pcts = [s["percentage"] for s in reversed(top)]
    categories = [s["category"] for s in reversed(top)]
    colours = [CATEGORY_COLOURS.get(c, PALETTE["slate"]) for c in categories]

    fig, ax = plt.subplots(figsize=(10, 7))
    fig.patch.set_facecolor("white")

    bars = ax.barh(names, counts, color=colours, edgecolor="white", height=0.65)

    # Annotate with count + percentage
    for bar, cnt, pct in zip(bars, counts, pcts):
        ax.text(
            bar.get_width() + 0.8, bar.get_y() + bar.get_height() / 2,
            f" {cnt}  ({pct:.0f}%)",
            va="center", fontsize=9, color=PALETTE["slate"],
        )

    _style_ax(ax, "Top 15 In-Demand Skills (from 76 Job Postings)", xlabel="Mentions")
    ax.set_xlim(0, max(counts) * 1.25)
    ax.xaxis.set_major_locator(mticker.MaxNLocator(integer=True))

    # Legend for categories
    unique_cats = list(dict.fromkeys(categories))  # preserve order
    handles = [
        plt.Rectangle((0, 0), 1, 1, fc=CATEGORY_COLOURS.get(c, PALETTE["slate"]))
        for c in unique_cats
    ]
    ax.legend(handles, unique_cats, loc="lower right", fontsize=8,
              framealpha=0.9, title="Category", title_fontsize=9)

    plt.tight_layout()
    path = out_dir / "01_top_skills.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info(f"  ✓ {path.name}")
    return str(path)


# ═══════════════════════════════════════════════════════════════════════════
#  CHART 2:  Skill Category Distribution (donut)
# ═══════════════════════════════════════════════════════════════════════════

def chart_category_donut(data: Dict, out_dir: Path) -> str:
    """Donut chart showing skill category proportions."""
    cat_dist = data["job_skill_analysis"]["category_distribution"]
    labels = list(cat_dist.keys())
    sizes = list(cat_dist.values())
    colours = [CATEGORY_COLOURS.get(l, PALETTE["slate"]) for l in labels]

    fig, ax = plt.subplots(figsize=(8, 8))
    fig.patch.set_facecolor("white")

    wedges, texts, autotexts = ax.pie(
        sizes, labels=None, colors=colours, autopct="%1.1f%%",
        startangle=140, pctdistance=0.78,
        wedgeprops=dict(width=0.45, edgecolor="white", linewidth=2),
    )
    for t in autotexts:
        t.set_fontsize(9)
        t.set_color("white")
        t.set_fontweight("bold")

    # Centre text
    ax.text(0, 0, f"{sum(sizes)}\nskill\nmentions",
            ha="center", va="center", fontsize=13, fontweight="bold",
            color=PALETTE["slate"])

    ax.legend(
        wedges, [f"{l}  ({s})" for l, s in zip(labels, sizes)],
        title="Category", loc="center left", bbox_to_anchor=(0.92, 0, 0.5, 1),
        fontsize=9, title_fontsize=10, frameon=False,
    )
    ax.set_title("Skill Category Distribution (Jobs)", fontsize=14,
                 fontweight="bold", pad=16, color="#1E293B")

    plt.tight_layout()
    path = out_dir / "02_category_donut.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info(f"  ✓ {path.name}")
    return str(path)


# ═══════════════════════════════════════════════════════════════════════════
#  CHART 3:  Skills-per-Job Distribution (histogram)
# ═══════════════════════════════════════════════════════════════════════════

def chart_skills_per_job(data: Dict, out_dir: Path) -> str:
    """Histogram of how many skills each job listing has."""
    counts = [j["skill_count"] for j in data["processed_jobs"]]
    avg = sum(counts) / len(counts) if counts else 0

    fig, ax = plt.subplots(figsize=(9, 5))
    fig.patch.set_facecolor("white")

    bins = range(0, max(counts) + 2)
    ax.hist(counts, bins=bins, color=PALETTE["primary"], edgecolor="white",
            alpha=0.85, rwidth=0.85)

    # Average line
    ax.axvline(avg, color=PALETTE["warm"], linewidth=2, linestyle="--", label=f"Mean = {avg:.1f}")
    ax.legend(fontsize=10, framealpha=0.9)

    _style_ax(ax, "Skills per Job Posting — Distribution",
              xlabel="Number of Skills Extracted", ylabel="Number of Jobs")
    ax.xaxis.set_major_locator(mticker.MaxNLocator(integer=True))
    ax.yaxis.set_major_locator(mticker.MaxNLocator(integer=True))

    plt.tight_layout()
    path = out_dir / "03_skills_per_job.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info(f"  ✓ {path.name}")
    return str(path)


# ═══════════════════════════════════════════════════════════════════════════
#  CHART 4:  Indeed vs LinkedIn — Top Skills (grouped bar)
# ═══════════════════════════════════════════════════════════════════════════

def chart_source_comparison(data: Dict, out_dir: Path) -> str:
    """Grouped bar chart comparing skill demand across Indeed & LinkedIn."""
    by_source = data["combined_skill_analysis"].get("skills_by_source", {})
    indeed = by_source.get("Indeed", {})
    linkedin = by_source.get("LinkedIn", {})

    # Union of top skills from both sources
    all_skills_counter: Counter = Counter()
    all_skills_counter.update(indeed)
    all_skills_counter.update(linkedin)
    top_skills = [s for s, _ in all_skills_counter.most_common(12)]

    # Need display names — load from combined top skills
    display_map = {
        s["skill"]: s["display_name"]
        for s in data["combined_skill_analysis"]["top_skills"]
    }

    labels = [display_map.get(s, s.title()) for s in top_skills]
    indeed_vals = [indeed.get(s, 0) for s in top_skills]
    linkedin_vals = [linkedin.get(s, 0) for s in top_skills]

    x = np.arange(len(labels))
    width = 0.35

    fig, ax = plt.subplots(figsize=(11, 6))
    fig.patch.set_facecolor("white")

    bars1 = ax.bar(x - width / 2, indeed_vals, width, label="Indeed (16 jobs)",
                   color=PALETTE["primary"], edgecolor="white")
    bars2 = ax.bar(x + width / 2, linkedin_vals, width, label="LinkedIn (60 jobs)",
                   color=PALETTE["secondary"], edgecolor="white")

    # Value labels
    for bar_group in [bars1, bars2]:
        for bar in bar_group:
            h = bar.get_height()
            if h > 0:
                ax.text(bar.get_x() + bar.get_width() / 2, h + 0.4,
                        str(int(h)), ha="center", va="bottom",
                        fontsize=8, color=PALETTE["slate"])

    _style_ax(ax, "Skill Demand: Indeed vs LinkedIn",
              xlabel="", ylabel="Mentions")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=35, ha="right", fontsize=9)
    ax.legend(fontsize=10, framealpha=0.9)
    ax.yaxis.set_major_locator(mticker.MaxNLocator(integer=True))

    plt.tight_layout()
    path = out_dir / "04_indeed_vs_linkedin.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info(f"  ✓ {path.name}")
    return str(path)


# ═══════════════════════════════════════════════════════════════════════════
#  CHART 5:  Jobs vs Repos — Skill Overlap (side-by-side bars)
# ═══════════════════════════════════════════════════════════════════════════

def chart_jobs_vs_repos(data: Dict, out_dir: Path) -> str:
    """Side-by-side comparison of skill frequency in jobs vs repos."""
    job_top = {s["skill"]: s for s in data["job_skill_analysis"]["top_skills"][:15]}
    repo_top = {s["skill"]: s for s in data["repo_skill_analysis"]["top_skills"][:15]}

    # Union of skills
    all_skills = list(dict.fromkeys(list(job_top.keys()) + list(repo_top.keys())))[:15]

    display_map = {}
    for d in [job_top, repo_top]:
        for k, v in d.items():
            display_map[k] = v["display_name"]

    labels = [display_map.get(s, s.title()) for s in all_skills]
    job_vals = [job_top[s]["count"] if s in job_top else 0 for s in all_skills]
    repo_vals = [repo_top[s]["count"] if s in repo_top else 0 for s in all_skills]

    x = np.arange(len(labels))
    width = 0.35

    fig, ax = plt.subplots(figsize=(11, 6))
    fig.patch.set_facecolor("white")

    ax.barh(x + width / 2, job_vals, width, label="Job Postings (76)",
            color=PALETTE["primary"], edgecolor="white")
    ax.barh(x - width / 2, repo_vals, width, label="GitHub Repos (29)",
            color=PALETTE["accent"], edgecolor="white")

    ax.set_yticks(x)
    ax.set_yticklabels(labels)
    ax.invert_yaxis()

    _style_ax(ax, "Jobs vs GitHub Repos — Skill Comparison", xlabel="Mentions")
    ax.legend(fontsize=10, loc="lower right", framealpha=0.9)
    ax.xaxis.set_major_locator(mticker.MaxNLocator(integer=True))

    plt.tight_layout()
    path = out_dir / "05_jobs_vs_repos.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info(f"  ✓ {path.name}")
    return str(path)


# ═══════════════════════════════════════════════════════════════════════════
#  CHART 6:  Skill Coverage Heatmap by Category
# ═══════════════════════════════════════════════════════════════════════════

def chart_category_heatmap(data: Dict, out_dir: Path) -> str:
    """Heatmap showing the top skills in each category and their counts."""
    top_skills = data["job_skill_analysis"]["top_skills"]

    # Group skills by category
    cat_groups: Dict[str, List] = {}
    for s in top_skills:
        cat = s["category"]
        cat_groups.setdefault(cat, []).append(s)

    # Only keep categories with at least 1 skill, limit 5 skills/category
    categories = [c for c in cat_groups if cat_groups[c]]
    grid_skills: List[str] = []
    grid_cats: List[str] = []
    grid_vals: List[float] = []
    for cat in categories:
        for entry in cat_groups[cat][:5]:
            grid_skills.append(entry["display_name"])
            grid_cats.append(cat)
            grid_vals.append(entry["percentage"])

    # Build a matrix (rows = categories, cols = skills within each)
    # Simpler approach: flat heatmap-style bar
    fig, ax = plt.subplots(figsize=(10, max(5, len(grid_skills) * 0.35 + 1)))
    fig.patch.set_facecolor("white")

    y_pos = np.arange(len(grid_skills))
    colours = [CATEGORY_COLOURS.get(c, PALETTE["slate"]) for c in grid_cats]

    bars = ax.barh(y_pos, grid_vals, color=colours, edgecolor="white", height=0.65)

    # Labels on bars
    for bar, pct in zip(bars, grid_vals):
        ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
                f"{pct:.1f}%", va="center", fontsize=8, color=PALETTE["slate"])

    ax.set_yticks(y_pos)
    ax.set_yticklabels(grid_skills, fontsize=9)
    ax.invert_yaxis()

    _style_ax(ax, "Skill Coverage by Category (% of jobs mentioning)",
              xlabel="% of Jobs")
    ax.set_xlim(0, 110)

    # Category separators
    prev_cat = None
    for i, cat in enumerate(grid_cats):
        if cat != prev_cat and prev_cat is not None:
            ax.axhline(i - 0.5, color=PALETTE["grid"], linewidth=1.5, linestyle="--")
        prev_cat = cat

    # Legend
    unique_cats_ordered = list(dict.fromkeys(grid_cats))
    handles = [
        plt.Rectangle((0, 0), 1, 1, fc=CATEGORY_COLOURS.get(c, PALETTE["slate"]))
        for c in unique_cats_ordered
    ]
    ax.legend(handles, unique_cats_ordered, loc="lower right", fontsize=8,
              framealpha=0.9, title="Category", title_fontsize=9)

    plt.tight_layout()
    path = out_dir / "06_category_heatmap.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info(f"  ✓ {path.name}")
    return str(path)


# ═══════════════════════════════════════════════════════════════════════════
#  SUMMARY CARD  (composite figure)
# ═══════════════════════════════════════════════════════════════════════════

def chart_summary_card(data: Dict, out_dir: Path) -> str:
    """
    A single-image summary card with key metrics + mini top-10 bar.
    Good for quick sharing / presentations.
    """
    ja = data["job_skill_analysis"]
    meta = data["metadata"]

    fig = plt.figure(figsize=(12, 5))
    fig.patch.set_facecolor("white")

    # ── LEFT: KPI cards ──────────────────────────────────────────────
    ax_kpi = fig.add_axes([0.02, 0.05, 0.38, 0.85])
    ax_kpi.axis("off")

    kpis = [
        ("Jobs Analysed",       str(ja["total_items_analyzed"])),
        ("Total Skill Mentions", str(ja["total_skill_mentions"])),
        ("Unique Skills",       str(ja["unique_skills_found"])),
        ("Avg Skills / Job",    str(ja["avg_skills_per_item"])),
        ("Top Skill",           ja["top_skills"][0]["display_name"]),
        ("Top Skill Coverage",  f"{ja['top_skills'][0]['percentage']}%"),
    ]

    ax_kpi.text(0.05, 0.97, "NLP Processing Summary",
                fontsize=16, fontweight="bold", color="#1E293B",
                va="top", transform=ax_kpi.transAxes)
    ax_kpi.text(0.05, 0.88, f"Processed: {meta['processing_date'][:10]}",
                fontsize=9, color=PALETTE["slate"],
                va="top", transform=ax_kpi.transAxes)

    for i, (label, value) in enumerate(kpis):
        y = 0.75 - i * 0.13
        ax_kpi.text(0.05, y, label, fontsize=10, color=PALETTE["slate"],
                    va="top", transform=ax_kpi.transAxes)
        ax_kpi.text(0.75, y, value, fontsize=12, fontweight="bold",
                    color=PALETTE["primary"], ha="right",
                    va="top", transform=ax_kpi.transAxes)

    # ── RIGHT: mini top-10 bar chart ─────────────────────────────────
    ax_bar = fig.add_axes([0.48, 0.12, 0.50, 0.78])

    top10 = ja["top_skills"][:10]
    names = [s["display_name"] for s in reversed(top10)]
    counts = [s["count"] for s in reversed(top10)]
    cats = [s["category"] for s in reversed(top10)]
    colours = [CATEGORY_COLOURS.get(c, PALETTE["slate"]) for c in cats]

    bars = ax_bar.barh(names, counts, color=colours, edgecolor="white", height=0.65)
    for bar, cnt in zip(bars, counts):
        ax_bar.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
                    str(cnt), va="center", fontsize=9, color=PALETTE["slate"])

    _style_ax(ax_bar, "Top 10 In-Demand Skills", xlabel="Mentions")
    ax_bar.set_xlim(0, max(counts) * 1.18)

    path = out_dir / "00_summary_card.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info(f"  ✓ {path.name}")
    return str(path)


# ═══════════════════════════════════════════════════════════════════════════
#  MAIN
# ═══════════════════════════════════════════════════════════════════════════

def generate_all(filepath: str = None, data_dir: str = "../../data") -> List[str]:
    """Generate all charts and return the list of output paths."""
    data = load_processed_data(filepath, data_dir)

    out_dir = Path(data_dir).resolve() / "charts"
    out_dir.mkdir(parents=True, exist_ok=True)
    logger.info(f"Charts will be saved to: {out_dir}")

    paths: List[str] = []
    print("\n" + "═" * 60)
    print("  GENERATING NLP VISUALIZATIONS")
    print("═" * 60)

    paths.append(chart_summary_card(data, out_dir))
    paths.append(chart_top_skills(data, out_dir))
    paths.append(chart_category_donut(data, out_dir))
    paths.append(chart_skills_per_job(data, out_dir))
    paths.append(chart_source_comparison(data, out_dir))
    paths.append(chart_jobs_vs_repos(data, out_dir))
    paths.append(chart_category_heatmap(data, out_dir))

    print(f"\n  {len(paths)} charts saved to: {out_dir}")
    print("═" * 60 + "\n")
    return paths


def main() -> None:
    parser = argparse.ArgumentParser(
        description="NLP Layer — Visualization Dashboard"
    )
    parser.add_argument(
        "--file", "-f", type=str, default=None,
        help="Path to a specific processed_data_*.json",
    )
    parser.add_argument(
        "--data-dir", "-d", type=str, default="../../data",
        help="Directory containing processed data (default: ../../data)",
    )
    args = parser.parse_args()
    generate_all(filepath=args.file, data_dir=args.data_dir)


if __name__ == "__main__":
    main()
