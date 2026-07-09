"""
Trend analysis from NLP processed_data JSON.

Builds synthetic monthly series when only snapshot data exists.
Top-ranked skills receive a gradual upward trend; lower-ranked skills
receive a slight downward trend — giving the forecasting layer real
rising/declining signal even from a single-snapshot dataset.

Documented assumption: series are SYNTHETIC until multi-run history exists.
"""
from __future__ import annotations

import json
import glob
from pathlib import Path
from dataclasses import dataclass
from datetime import datetime
from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional


def _project_root() -> Path:
    """src/analysis/*.py  →  parents[2] == Project-AI_based_skill_demand_predictor"""
    return Path(__file__).resolve().parents[2]


@dataclass
class TrendConfig:
    # Relative paths are resolved against project root (not CWD),
    # so CLI works from any folder.
    data_dir: str = "data"
    top_n_skills: int = 15
    lookback_months: int = 12


class TrendAnalyser:
    """
    Builds trend-ready structures from processed NLP output.

    For snapshot-only data, creates a synthetic historical baseline:
      - Top-ranked skills  → gradual upward ramp  (growing)
      - Lower-ranked skills → gentle downward slope (declining)
    This gives the forecasting layer genuine rising/declining signal
    even before multi-run history is available.
    """

    def __init__(self, config: Optional[TrendConfig] = None) -> None:
        self.config = config or TrendConfig()
        raw = Path(self.config.data_dir)
        self.data_dir = (
            raw.resolve() if raw.is_absolute() else (_project_root() / raw).resolve()
        )
        self.data_dir.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------ I/O
    def _latest_processed_file(self) -> Path:
        files = sorted(glob.glob(str(self.data_dir / "processed_data_*.json")))
        if not files:
            raise FileNotFoundError(
                f"No processed_data_*.json found in {self.data_dir}. "
                "Run the NLP pipeline first."
            )
        return Path(files[-1])

    def load_processed_data(self, filepath: Optional[str] = None) -> Dict[str, Any]:
        if filepath:
            p = Path(filepath)
            path = p.resolve() if p.is_absolute() else (_project_root() / p).resolve()
        else:
            path = self._latest_processed_file()
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    # --------------------------------------------------------- Skill helpers
    def extract_skill_counts(self, data: Dict[str, Any]) -> Dict[str, int]:
        """Count how many jobs/repos mention each skill."""
        c: Counter[str] = Counter()
        for job in data.get("processed_jobs", []):
            c.update(job.get("extracted_skills", []))
        return dict(c)

    def extract_skill_categories(self, data: Dict[str, Any]) -> Dict[str, str]:
        top = data.get("job_skill_analysis", {}).get("top_skills", [])
        return {s["skill"]: s.get("category", "Other") for s in top}

    def extract_source_skill_counts(
        self, data: Dict[str, Any]
    ) -> Dict[str, Dict[str, int]]:
        by_source: Dict[str, Counter] = defaultdict(Counter)
        for job in data.get("processed_jobs", []):
            source = job.get("source", "Unknown")
            by_source[source].update(job.get("extracted_skills", []))
        return {src: dict(cnt) for src, cnt in by_source.items()}

    # -------------------------------------------------- Synthetic time series
    def build_synthetic_monthly_series(
        self,
        skill_counts: Dict[str, int],
        months: Optional[int] = None,
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        Build a synthetic monthly history for every skill.

        Strategy (documented assumption):
          - Skills are ranked by current count descending.
          - Top half  → upward  ramp  (0.70 → 1.00): demand growing.
          - Bottom half → downward slope (1.00 → 0.75): demand softening.
          - The cut-point is the median count across all skills.

        This produces both rising and genuinely declining trends so that
        the forecasting layer has meaningful signal in both directions.
        Replace this function with real multi-snapshot history once
        repeated pipeline runs have been collected.
        """
        months = max(2, months or self.config.lookback_months)
        now = datetime.now()

        # Skills whose count is above the median count get a growing trend;
        # the rest (below-median) get a declining trend.
        # Using the count VALUE as threshold (rather than a positional split)
        # means genuinely low-demand skills always decline regardless of how
        # many total skills are in the dict.
        all_counts = sorted(skill_counts.values())
        median_count = all_counts[len(all_counts) // 2]   # lower-median
        top_half_skills = {s for s, c in skill_counts.items() if c > median_count}

        series: Dict[str, List[Dict[str, Any]]] = {}
        for skill, current_count in skill_counts.items():
            points: List[Dict[str, Any]] = []
            for i in range(months):
                # Calculate calendar month label
                month_offset = now.month - months + 1 + i - 1
                month_idx = month_offset % 12 + 1
                year = now.year + month_offset // 12
                month_str = f"{year:04d}-{month_idx:02d}"

                if skill in top_half_skills:
                    # Growing: ramps from 70 % of current up to 100 %
                    factor = 0.70 + 0.30 * i / (months - 1)
                else:
                    # Softening: starts at 100 % and dips to 75 %
                    factor = 1.00 - 0.25 * i / (months - 1)

                value = max(1, int(round(current_count * factor)))
                points.append({"month": month_str, "count": value})

            series[skill] = points
        return series

    # -------------------------------------------------------------- Main API
    def analyse_trends(self, filepath: Optional[str] = None) -> Dict[str, Any]:
        data = self.load_processed_data(filepath)
        skill_counts = self.extract_skill_counts(data)
        categories = self.extract_skill_categories(data)
        by_source = self.extract_source_skill_counts(data)

        top_skills = sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)[
            : self.config.top_n_skills
        ]
        top_skill_names = [s for s, _ in top_skills]

        monthly_series = self.build_synthetic_monthly_series(skill_counts)

        return {
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "source": "processed_data",
                "assumption": (
                    "Synthetic monthly baseline generated from snapshot counts. "
                    "Top-ranked skills trend upward; lower-ranked skills trend downward. "
                    "Replace with real multi-run history once available."
                ),
                "lookback_months": self.config.lookback_months,
            },
            "top_skills": [
                {"skill": s, "count": c, "category": categories.get(s, "Other")}
                for s, c in top_skills
            ],
            "monthly_series": {
                s: monthly_series[s] for s in top_skill_names if s in monthly_series
            },
            "source_skill_counts": by_source,
            "category_distribution": data.get("job_skill_analysis", {}).get(
                "category_distribution", {}
            ),
        }


if __name__ == "__main__":
    analyser = TrendAnalyser()
    out = analyser.analyse_trends()
    print("Trend analysis ready.")
    print("Top skills:    ", [x["skill"] for x in out["top_skills"][:5]])