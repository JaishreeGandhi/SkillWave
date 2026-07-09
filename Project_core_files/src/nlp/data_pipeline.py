"""
NLP Data Pipeline — Standalone Processor
==========================================
Processes *already-mined* data through the NLP layer to produce a
skill-enriched dataset ready for the Analysis & Forecasting team.

Workflow
--------
1. **Discover** the latest ``mining_results_*.json`` in ``data/``.
2. **Load** jobs + repos from that file.
3. **Enrich** — recover LinkedIn titles/companies from URL slugs.
4. **Extract** skills (text matching + role inference).
5. **Analyse** — frequency, category distribution, per-source breakdown.
6. **Save** ``processed_data_<timestamp>.json`` into ``data/``.
7. **Report** — print a human-readable summary to the terminal.

Why no mining dependency?
    Pulkit (NLP) can run this independently without Selenium, Chrome, or
    an internet connection.  Mining already happened; this layer only
    transforms the JSON that was produced.

Usage
-----
    cd src/nlp
    python data_pipeline.py              # auto-discovers latest data
    python data_pipeline.py --file ../../data/mining_results_20260217_215806.json
"""

import json
import glob
import logging
import argparse
from pathlib import Path
from datetime import datetime
from typing import Any, Dict, List, Optional

from skill_extractor import SkillExtractor

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════
#  NLP DATA PIPELINE
# ═══════════════════════════════════════════════════════════════════════════

class NLPDataPipeline:
    """
    End-to-end NLP processing of mined job & repo data.

    Parameters
    ----------
    data_dir : str or Path
        Folder containing ``mining_results_*.json`` files and where
        ``processed_data_*.json`` will be written.
    """

    def __init__(self, data_dir: str = None) -> None:
        if data_dir is None:
            self.data_dir = Path(__file__).parent.parent.parent / "data"
        else:
            self.data_dir = Path(data_dir).resolve()
        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.extractor = SkillExtractor()

        # Raw inputs
        self.raw_jobs: List[Dict] = []
        self.raw_repos: List[Dict] = []
        self.raw_stats: Dict = {}
        self.source_file: Optional[str] = None

        # Processed outputs
        self.processed_jobs: List[Dict] = []
        self.processed_repos: List[Dict] = []
        self.job_analysis: Dict = {}
        self.repo_analysis: Dict = {}
        self.combined_analysis: Dict = {}

    # ──────────────────────────────────────────────────────────────────
    #  1.  DISCOVER  latest mined data
    # ──────────────────────────────────────────────────────────────────

    def discover_latest_data(self) -> Path:
        """
        Find the most recent ``mining_results_*.json`` in *data_dir*.

        Raises FileNotFoundError if nothing matches.
        """
        pattern = str(self.data_dir / "mining_results_*.json")
        files = sorted(glob.glob(pattern))
        if not files:
            raise FileNotFoundError(
                f"No mining_results_*.json found in {self.data_dir}.\n"
                "Run the mining module first, or pass --file <path>."
            )
        latest = Path(files[-1])
        logger.info(f"Discovered data file: {latest.name}")
        return latest

    # ──────────────────────────────────────────────────────────────────
    #  2.  LOAD
    # ──────────────────────────────────────────────────────────────────

    def load_data(self, filepath: Optional[str] = None) -> None:
        """Load mined data from a JSON file (or auto-discover)."""
        if filepath:
            path = Path(filepath).resolve()
        else:
            path = self.discover_latest_data()

        logger.info(f"Loading data from {path} …")
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.raw_jobs = data.get("jobs", [])
        self.raw_repos = data.get("repos", [])
        self.raw_stats = data.get("stats", {})
        self.source_file = str(path)

        logger.info(
            f"Loaded {len(self.raw_jobs)} jobs and "
            f"{len(self.raw_repos)} repos"
        )

    # ──────────────────────────────────────────────────────────────────
    #  3.  ENRICH  (pre-processing)
    # ──────────────────────────────────────────────────────────────────

    def _enrich_jobs(self) -> None:
        """
        Pre-process jobs before skill extraction:
          - Parse LinkedIn URLs to recover title / company.
          - Normalise empty or placeholder fields.
        """
        enriched_count = 0
        for job in self.raw_jobs:
            title = (job.get("title") or "").strip()
            company = (job.get("company") or "").strip()
            url = job.get("job_url", "")

            # LinkedIn jobs often have empty title — parse from URL
            if (not title or title == "N/A") and "linkedin.com" in url:
                parsed = self.extractor.parse_linkedin_url(url)
                if parsed["title"]:
                    job["title"] = parsed["title"]
                    enriched_count += 1
                if parsed["company"] and company in ("", "N/A"):
                    job["company"] = parsed["company"]

        if enriched_count:
            logger.info(f"Enriched {enriched_count} LinkedIn jobs from URL slugs")

    # ──────────────────────────────────────────────────────────────────
    #  4.  EXTRACT  skills
    # ──────────────────────────────────────────────────────────────────

    def _extract_skills(self) -> None:
        """Run skill extraction on all jobs and repos."""
        self.processed_jobs = self.extractor.process_jobs_batch(self.raw_jobs)
        self.processed_repos = self.extractor.process_repos_batch(self.raw_repos)

    # ──────────────────────────────────────────────────────────────────
    #  5.  ANALYSE
    # ──────────────────────────────────────────────────────────────────

    def _analyse(self) -> None:
        """Compute statistics on extracted skills."""
        self.job_analysis = self.extractor.analyze_skills(self.processed_jobs)
        self.repo_analysis = self.extractor.analyze_skills(self.processed_repos)

        # Combined analysis across all items
        all_items = self.processed_jobs + self.processed_repos
        self.combined_analysis = self.extractor.analyze_skills(all_items)

        # Source breakdown (jobs only)
        source_skills: Dict[str, List[str]] = {}
        for job in self.processed_jobs:
            source = job.get("source", "Unknown")
            source_skills.setdefault(source, []).extend(
                job.get("extracted_skills", [])
            )
        self.combined_analysis["skills_by_source"] = {
            src: dict(
                sorted(
                    {s: c for s, c in __import__("collections").Counter(skills).items()}.items(),
                    key=lambda x: x[1],
                    reverse=True,
                )[:10]
            )
            for src, skills in source_skills.items()
        }

    # ──────────────────────────────────────────────────────────────────
    #  6.  SAVE  processed data
    # ──────────────────────────────────────────────────────────────────

    def _build_output(self) -> Dict[str, Any]:
        """Assemble the final JSON output."""
        return {
            "metadata": {
                "pipeline_version": "2.0",
                "source_file": self.source_file,
                "processing_date": datetime.now().isoformat(),
                "processor": "NLPDataPipeline",
            },
            "processed_jobs": [
                {
                    "job_id": j.get("job_id"),
                    "title": j.get("title"),
                    "company": j.get("company"),
                    "location": j.get("location"),
                    "source": j.get("source"),
                    "extracted_skills": j.get("extracted_skills", []),
                    "skill_count": j.get("skill_count", 0),
                    "skill_categories": j.get("skill_categories", {}),
                }
                for j in self.processed_jobs
            ],
            "processed_repos": [
                {
                    "repo_name": r.get("repo_name"),
                    "description": r.get("description"),
                    "language": r.get("language"),
                    "stars_today": r.get("stars_today"),
                    "extracted_skills": r.get("extracted_skills", []),
                    "skill_count": r.get("skill_count", 0),
                    "skill_categories": r.get("skill_categories", {}),
                }
                for r in self.processed_repos
            ],
            "job_skill_analysis": self.job_analysis,
            "repo_skill_analysis": self.repo_analysis,
            "combined_skill_analysis": self.combined_analysis,
            "mining_stats": self.raw_stats,
        }

    def save(self, filename: Optional[str] = None) -> str:
        """Write processed output to JSON. Returns the file path."""
        if filename is None:
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"processed_data_{ts}.json"

        filepath = self.data_dir / filename
        output = self._build_output()

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(output, f, indent=2, ensure_ascii=False)

        logger.info(f"Processed data saved → {filepath}")
        return str(filepath)

    # ──────────────────────────────────────────────────────────────────
    #  7.  REPORT  (terminal summary)
    # ──────────────────────────────────────────────────────────────────

    def print_report(self) -> None:
        """Print a human-readable summary to stdout."""
        W = 72  # report width

        def bar(count: int, max_count: int, width: int = 25) -> str:
            filled = int(count / max_count * width) if max_count else 0
            return "█" * filled + "░" * (width - filled)

        print("\n" + "═" * W)
        print("  NLP PROCESSING REPORT")
        print("═" * W)
        print(f"  Source:     {self.source_file}")
        print(f"  Date:       {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"  Jobs:       {len(self.processed_jobs)}")
        print(f"  Repos:      {len(self.processed_repos)}")

        # ── Job skill analysis ───────────────────────────────────────
        ja = self.job_analysis
        print("\n" + "─" * W)
        print("  JOB SKILL ANALYSIS")
        print("─" * W)
        print(f"  Total skill mentions : {ja.get('total_skill_mentions', 0)}")
        print(f"  Unique skills found  : {ja.get('unique_skills_found', 0)}")
        print(f"  Avg skills / job     : {ja.get('avg_skills_per_item', 0)}")

        top = ja.get("top_skills", [])
        max_c = top[0]["count"] if top else 1
        print(f"\n  {'Rank':<5} {'Skill':<25} {'Bar':<27} {'Count':>5}  {'%':>6}")
        print(f"  {'─'*5} {'─'*25} {'─'*27} {'─'*5}  {'─'*6}")
        for i, entry in enumerate(top[:20], 1):
            print(
                f"  {i:<5} {entry['display_name']:<25} "
                f"{bar(entry['count'], max_c):<27} "
                f"{entry['count']:>5}  {entry['percentage']:>5.1f}%"
            )

        # ── Category distribution ────────────────────────────────────
        cats = ja.get("category_distribution", {})
        if cats:
            print(f"\n  SKILL CATEGORIES (jobs)")
            print(f"  {'─'*50}")
            total_cat = sum(cats.values())
            for cat, cnt in sorted(cats.items(), key=lambda x: -x[1]):
                pct = cnt / total_cat * 100 if total_cat else 0
                print(f"    {cat:<35} {cnt:>4}  ({pct:>5.1f}%)")

        # ── Repo skill analysis ──────────────────────────────────────
        ra = self.repo_analysis
        print("\n" + "─" * W)
        print("  REPO SKILL ANALYSIS")
        print("─" * W)
        print(f"  Total skill mentions : {ra.get('total_skill_mentions', 0)}")
        print(f"  Unique skills found  : {ra.get('unique_skills_found', 0)}")
        print(f"  Avg skills / repo    : {ra.get('avg_skills_per_item', 0)}")
        rtop = ra.get("top_skills", [])
        if rtop:
            max_r = rtop[0]["count"]
            print(f"\n  Top repo skills:")
            for i, entry in enumerate(rtop[:10], 1):
                print(
                    f"    {i:>2}. {entry['display_name']:<20} "
                    f"{bar(entry['count'], max_r, 15)} "
                    f"{entry['count']}"
                )

        # ── Sample enriched jobs ─────────────────────────────────────
        print("\n" + "─" * W)
        print("  SAMPLE ENRICHED JOBS (first 5)")
        print("─" * W)
        for j in self.processed_jobs[:5]:
            skills_str = ", ".join(
                self.extractor.get_display_name(s)
                for s in j.get("extracted_skills", [])[:8]
            )
            more = "…" if j.get("skill_count", 0) > 8 else ""
            print(f"  [{j.get('source', '?'):>8}]  {j.get('title', 'N/A'):<40}")
            print(f"            → {skills_str}{more}  ({j.get('skill_count', 0)} skills)")

        print("\n" + "═" * W)
        print("  PIPELINE COMPLETE ✓")
        print("═" * W + "\n")

    # ══════════════════════════════════════════════════════════════════
    #  PUBLIC:  run everything
    # ══════════════════════════════════════════════════════════════════

    def run(self, filepath: Optional[str] = None) -> str:
        """
        Execute the full pipeline and return the output file path.

        Parameters
        ----------
        filepath : str, optional
            Explicit path to a ``mining_results_*.json``.  If omitted the
            latest file in *data_dir* is used.
        """
        logger.info("=" * 72)
        logger.info("  STARTING NLP DATA PIPELINE")
        logger.info("=" * 72)

        # Step 1 + 2: discover & load
        self.load_data(filepath)

        # Step 3: enrich
        logger.info("[Step 1/4]  Enriching LinkedIn jobs from URL slugs …")
        self._enrich_jobs()

        # Step 4: extract
        logger.info("[Step 2/4]  Extracting skills …")
        self._extract_skills()

        # Step 5: analyse
        logger.info("[Step 3/4]  Analysing skill frequencies …")
        self._analyse()

        # Step 6: save
        logger.info("[Step 4/4]  Saving processed data …")
        output_path = self.save()

        # Step 7: report
        self.print_report()

        return output_path


# ═══════════════════════════════════════════════════════════════════════════
#  CLI ENTRY POINT
# ═══════════════════════════════════════════════════════════════════════════

def main() -> None:
    parser = argparse.ArgumentParser(
        description="NLP Data Pipeline — process mined job/repo data"
    )
    parser.add_argument(
        "--file", "-f",
        type=str,
        default=None,
        help="Path to a specific mining_results_*.json (auto-discovers if omitted)",
    )
    parser.add_argument(
        "--data-dir", "-d",
        type=str,
        default=None,
        help="Directory containing data files (default: auto-resolves to Project_core_files/data)",
    )
    args = parser.parse_args()

    pipeline = NLPDataPipeline(data_dir=args.data_dir)
    output = pipeline.run(filepath=args.file)
    print(f"Output saved to: {output}")


if __name__ == "__main__":
    main()
