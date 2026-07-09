"""
SkillWave — Forecasting & Recommendation Module
-------------------------------------------------
Implements:
  1. Skill demand forecasting  (linear regression with Prophet fallback)
  2. Skill recommendations     (content-based cosine similarity)
  3. Salary prediction         (RandomForestRegressor)
  4. Career path optimisation  (role-aware gap analysis)
  5. CLI entry points

Usage
-----
  # As a module
  from src.analysis.forecasting import recommend_skills, predict_salary, suggest_career_path

  # As a CLI tool  (run from project root)
  python -m src.analysis.forecasting --help
"""

from __future__ import annotations

import json
import re
import argparse
from pathlib import Path
from datetime import datetime
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import MultiLabelBinarizer, LabelEncoder
from sklearn.metrics.pairwise import cosine_similarity

# ---------------------------------------------------------------------------
# Compatibility import: works both as `python forecasting.py` (bare) and
# as `from src.analysis.forecasting import …` (package import).
# ---------------------------------------------------------------------------
try:
    from .trend_analysis import TrendAnalyser, TrendConfig
except ImportError:
    from trend_analysis import TrendAnalyser, TrendConfig  # type: ignore


def _project_root() -> Path:
    """src/analysis/*.py  →  parents[2] == Project-AI_based_skill_demand_predictor"""
    return Path(__file__).resolve().parents[2]


# ---------------------------------------------------------------------------
# Role → required-skill mapping
# Extend this dict whenever new roles need to be supported.
# ---------------------------------------------------------------------------
ROLE_SKILL_MAP: Dict[str, List[str]] = {
    # Data roles
    "data scientist": [
        "python", "machine learning", "statistics", "pandas", "numpy",
        "sql", "tensorflow", "pytorch", "data analysis", "deep learning",
    ],
    "data analyst": [
        "sql", "python", "data analysis", "tableau", "power bi",
        "statistics", "pandas", "excel",
    ],
    "data engineer": [
        "python", "sql", "apache spark", "airflow", "etl",
        "data warehousing", "docker", "aws", "git",
    ],
    "machine learning engineer": [
        "python", "machine learning", "tensorflow", "pytorch", "mlops",
        "docker", "aws", "numpy", "pandas", "deep learning",
    ],
    # Software roles
    "frontend developer": [
        "javascript", "react", "html", "css", "typescript",
        "node.js", "git", "rest api",
    ],
    "backend developer": [
        "python", "java", "sql", "rest api", "django", "flask",
        "docker", "git", "aws",
    ],
    "fullstack developer": [
        "javascript", "react", "node.js", "python", "sql",
        "rest api", "docker", "git", "html", "css",
    ],
    "software engineer": [
        "python", "java", "git", "sql", "rest api",
        "docker", "agile", "javascript",
    ],
    # DevOps / Cloud
    "devops engineer": [
        "docker", "aws", "git", "python", "agile",
        "apache spark", "airflow",
    ],
}

# Canonical alias map so user input like "ML engineer" still hits the dict
ROLE_ALIASES: Dict[str, str] = {
    "ml engineer": "machine learning engineer",
    "ai engineer": "machine learning engineer",
    "data science": "data scientist",
    "analyst": "data analyst",
    "front end": "frontend developer",
    "back end": "backend developer",
    "full stack": "fullstack developer",
    "full-stack": "fullstack developer",
    "swe": "software engineer",
    "dev": "software engineer",
}


def _normalise_role(role: str) -> str:
    """Lower-case and resolve aliases."""
    clean = role.strip().lower()
    return ROLE_ALIASES.get(clean, clean)


# ---------------------------------------------------------------------------
# Data loading utilities
# ---------------------------------------------------------------------------
def load_processed_data(data_path: Optional[str] = None) -> dict:
    """Load the latest (or specified) processed JSON from the data directory."""
    if data_path is None:
        data_dir = _project_root() / "data"
        files = sorted(data_dir.glob("processed_data_*.json"))
        if not files:
            raise FileNotFoundError(
                "No processed_data_*.json found in data/. Run the NLP pipeline first."
            )
        data_path = files[-1]
    with open(data_path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_jobs_df(data_path: Optional[str] = None) -> pd.DataFrame:
    return pd.DataFrame(load_processed_data(data_path).get("processed_jobs", []))


def get_skill_analysis(data_path: Optional[str] = None) -> dict:
    return load_processed_data(data_path).get("job_skill_analysis", {})


# ---------------------------------------------------------------------------
# 1.  Skill recommendations  (content-based cosine similarity)
# ---------------------------------------------------------------------------
def recommend_skills(
    user_skills: List[str],
    top_n: int = 5,
    data_path: Optional[str] = None,
    n_similar_jobs: int = 10,
) -> List[Dict[str, Any]]:
    """
    Recommend skills the user should learn next.

    Approach — content-based filtering:
      1. Build a binary job × skill matrix.
      2. Represent the user as a skill vector in the same space.
      3. Find the N most similar jobs via cosine similarity.
      4. From those jobs, collect skills the user does not yet have.
      5. Rank candidates by how often they appear in the similar jobs.

    Returns a list of dicts: [{"skill": ..., "score": ..., "in_jobs": ...}, ...]
    """
    data = load_processed_data(data_path)
    jobs = data.get("processed_jobs", [])

    if not jobs:
        return []

    # Build skill matrix
    all_job_skills = [j.get("extracted_skills", []) for j in jobs]
    mlb = MultiLabelBinarizer()
    job_matrix = mlb.fit_transform(all_job_skills)  # shape: (n_jobs, n_skills)
    all_skills = list(mlb.classes_)

    # User vector in the same skill space
    user_vec = mlb.transform([user_skills])  # shape: (1, n_skills)

    # Cosine similarity between the user and every job
    sims = cosine_similarity(user_vec, job_matrix)[0]  # shape: (n_jobs,)

    # Pick the top-N most similar jobs (skip jobs with 0 similarity)
    top_indices = np.argsort(sims)[::-1][:n_similar_jobs]
    similar_jobs = [jobs[i] for i in top_indices if sims[i] > 0]

    if not similar_jobs:
        # Fall back to plain popularity ranking if the user shares no skills with any job
        top_skills_raw = [
            s["skill"]
            for s in data.get("job_skill_analysis", {}).get("top_skills", [])
        ]
        missing = [s for s in top_skills_raw if s not in user_skills][:top_n]
        return [{"skill": s, "score": 0.0, "in_jobs": 0} for s in missing]

    # Count how often each missing skill appears in the similar jobs
    candidate_counts: Dict[str, int] = {}
    for job in similar_jobs:
        for skill in job.get("extracted_skills", []):
            if skill not in user_skills:
                candidate_counts[skill] = candidate_counts.get(skill, 0) + 1

    # Rank by frequency and return top_n
    ranked = sorted(candidate_counts.items(), key=lambda x: x[1], reverse=True)
    total_similar = len(similar_jobs)
    return [
        {
            "skill": skill,
            "score": round(count / total_similar, 2),
            "in_jobs": count,
        }
        for skill, count in ranked[:top_n]
    ]


# ---------------------------------------------------------------------------
# 2.  Salary prediction  (RandomForestRegressor)
# ---------------------------------------------------------------------------
def _parse_salary(salary_str: str) -> Optional[float]:
    """Parse a salary string to a float (supports INR, USD, annual/monthly)."""
    if not salary_str or not isinstance(salary_str, str):
        return None
    s = salary_str.replace(",", "").replace("₹", "").replace("$", "").lower()
    match = re.search(r"(\d{4,7})", s)
    if not match:
        return None
    val = float(match.group(1))
    if "lakh" in s:
        val *= 100_000
    if "k" in s:
        val *= 1_000
    if "month" in s:
        val *= 12
    return val


def predict_salary(
    title: str,
    skills: List[str],
    data_path: Optional[str] = None,
) -> Any:
    """
    Predict salary for a given job title + skill set using a RandomForestRegressor.
    Returns a float (annual salary) or the string 'N/A' when salary data is absent.
    """
    df = get_jobs_df(data_path)

    if "salary" not in df.columns or "title" not in df.columns:
        print("[WARN] No salary or title data in dataset.")
        return "N/A"

    df = df.dropna(subset=["salary", "title"])
    if df.empty:
        return "N/A"

    df = df.copy()
    df["salary_num"] = df["salary"].apply(_parse_salary)
    df = df.dropna(subset=["salary_num"])

    if len(df) < 10:
        mean = df["salary_num"].mean()
        return float(mean) if not np.isnan(mean) else "N/A"

    le = LabelEncoder()
    df["title_enc"] = le.fit_transform(df["title"])

    mlb = MultiLabelBinarizer()
    X_skills = mlb.fit_transform(df["extracted_skills"])
    X = np.hstack([df["title_enc"].values.reshape(-1, 1), X_skills])
    y = df["salary_num"].values

    model = RandomForestRegressor(n_estimators=50, random_state=42)
    model.fit(X, y)

    title_enc_val = (
        le.transform([title]) if title in le.classes_ else np.array([0])
    )
    skills_vec = mlb.transform([skills])
    X_input = np.hstack([title_enc_val.reshape(-1, 1), skills_vec])
    return float(model.predict(X_input)[0])


# ---------------------------------------------------------------------------
# 3.  Career path optimisation  (role-aware gap analysis)
# ---------------------------------------------------------------------------
def suggest_career_path(
    user_skills: List[str],
    target_role: Optional[str] = None,
    data_path: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Suggest the next skills for a user to learn toward a target role.

    If target_role is recognised in ROLE_SKILL_MAP, recommendations are
    filtered to that role's required skills and ordered by role priority.
    If the role is not recognised, falls back to popularity-based ranking
    across all job postings.

    Returns
    -------
    {
        "target_role"       : str,
        "role_recognised"   : bool,
        "missing_skills"    : [str, ...],   # skills to learn, priority order
        "already_have"      : [str, ...],   # user's matching skills
        "completion_pct"    : float,        # how far along toward the role
        "recommended_order" : [str, ...],   # same as missing_skills
    }
    """
    normalised_role = _normalise_role(target_role) if target_role else None
    role_recognised = normalised_role in ROLE_SKILL_MAP if normalised_role else False

    if role_recognised:
        required_skills = ROLE_SKILL_MAP[normalised_role]
        user_set = set(s.lower() for s in user_skills)

        already_have = [s for s in required_skills if s in user_set]
        missing = [s for s in required_skills if s not in user_set]
        completion_pct = round(len(already_have) / len(required_skills) * 100, 1)
    else:
        # Fallback: popularity-ranked missing skills across all jobs
        analysis = get_skill_analysis(data_path)
        all_top = [s["skill"] for s in analysis.get("top_skills", [])]
        user_set = set(s.lower() for s in user_skills)
        already_have = [s for s in all_top if s in user_set]
        missing = [s for s in all_top if s not in user_set]
        completion_pct = 0.0  # no baseline to measure against

    return {
        "target_role": target_role or "Any",
        "role_recognised": role_recognised,
        "missing_skills": missing[:10],
        "already_have": already_have,
        "completion_pct": completion_pct,
        "recommended_order": missing[:10],
    }


# ---------------------------------------------------------------------------
# 4.  Forecasting engine
# ---------------------------------------------------------------------------
class SkillForecaster:
    """
    Generates 6-month skill demand forecasts from trend data produced by TrendAnalyser.

    Uses Prophet when available and the series has ≥ 8 data points;
    falls back to linear regression otherwise.
    """

    def __init__(self, horizon_months: int = 6, data_dir: str = "data") -> None:
        self.horizon_months = horizon_months
        raw = Path(data_dir)
        self.data_dir = (
            raw.resolve() if raw.is_absolute() else (_project_root() / raw).resolve()
        )
        self.data_dir.mkdir(parents=True, exist_ok=True)

    # -------------------------------------------- forecasting helpers
    def _linear_forecast(self, y: List[int], horizon: int) -> List[int]:
        x = np.arange(len(y)).reshape(-1, 1)
        model = LinearRegression()
        model.fit(x, np.array(y))
        future_x = np.arange(len(y), len(y) + horizon).reshape(-1, 1)
        return [max(0, int(round(v))) for v in model.predict(future_x)]

    def _prophet_forecast(
        self, series: List[Dict[str, Any]], horizon: int
    ) -> Optional[List[int]]:
        try:
            from prophet import Prophet
        except ImportError:
            return None

        if len(series) < 8:
            return None

        try:
            df = pd.DataFrame(
                {
                    "ds": [f"{p['month']}-01" for p in series],
                    "y": [float(p["count"]) for p in series],
                }
            )
            m = Prophet(
                yearly_seasonality=True,
                weekly_seasonality=False,
                daily_seasonality=False,
            )
            m.fit(df)
            future = m.make_future_dataframe(periods=horizon, freq="MS")
            fc = m.predict(future).tail(horizon)["yhat"].tolist()
            return [max(0, int(round(v))) for v in fc]
        except Exception:
            return None

    # ----------------------------------------------------- main forecast
    def forecast_from_trends(self, trend_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Forecast skill demand for the next `horizon_months` months.

        Returns
        -------
        {
            "metadata"            : {...},
            "forecast_results"    : [{skill, growth_pct, trajectory, ...}, ...],
            "top_rising_skills"   : [...],   # largest positive growth_pct
            "top_declining_skills": [...],   # genuinely negative growth_pct
        }
        """
        monthly_series = trend_data.get("monthly_series", {})
        results: List[Dict[str, Any]] = []

        now = datetime.now()
        future_months: List[str] = []
        for i in range(1, self.horizon_months + 1):
            total_m = now.month + i
            y = now.year + (total_m - 1) // 12
            m = (total_m - 1) % 12 + 1
            future_months.append(f"{y:04d}-{m:02d}")

        for skill_info in trend_data.get("top_skills", []):
            skill = skill_info["skill"]
            category = skill_info.get("category", "Other")
            series = monthly_series.get(skill, [])
            if not series:
                continue

            y_hist = [p["count"] for p in series]
            pred = self._prophet_forecast(series, self.horizon_months)
            model_used = "prophet"
            if pred is None:
                pred = self._linear_forecast(y_hist, self.horizon_months)
                model_used = "linear_regression"

            last = y_hist[-1] if y_hist else 0
            avg_future = float(np.mean(pred)) if pred else 0.0
            growth_pct = (
                round(((avg_future - last) / last) * 100, 2) if last > 0 else 0.0
            )

            trajectory = [
                {"month": month, "forecast_count": value}
                for month, value in zip(future_months, pred)
            ]

            results.append(
                {
                    "skill": skill,
                    "category": category,
                    "current_count": last,
                    "forecast_avg_next_n_months": round(avg_future, 2),
                    "growth_pct": growth_pct,
                    "trajectory": trajectory,
                    "model_used": model_used,
                }
            )

        # Sort for rising / declining — only flag skills with negative growth as declining
        sorted_by_growth = sorted(results, key=lambda x: x["growth_pct"], reverse=True)
        declining = [r for r in results if r["growth_pct"] < 0]

        return {
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "horizon_months": self.horizon_months,
                "note": (
                    "Forecasts based on synthetic monthly baseline. "
                    "'top_declining_skills' contains only skills with negative projected growth."
                ),
            },
            "forecast_results": results,
            "top_rising_skills": sorted_by_growth[:10],
            "top_declining_skills": sorted(declining, key=lambda x: x["growth_pct"])[:10],
        }

    def save_results(
        self, payload: Dict[str, Any], prefix: str = "analysis_results"
    ) -> str:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        out_path = self.data_dir / f"{prefix}_{ts}.json"
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)
        return str(out_path)


# ---------------------------------------------------------------------------
# 5.  Full pipeline runner
# ---------------------------------------------------------------------------
def run_full_pipeline(
    processed_file: Optional[str] = None,
    data_dir: str = "data",
    horizon_months: int = 6,
) -> str:
    """Run TrendAnalyser → SkillForecaster and save the combined output."""
    analyser = TrendAnalyser(TrendConfig(data_dir=data_dir))
    trend_data = analyser.analyse_trends(filepath=processed_file)

    forecaster = SkillForecaster(horizon_months=horizon_months, data_dir=data_dir)
    forecast_data = forecaster.forecast_from_trends(trend_data)

    final_payload = {
        "pipeline": "analysis_forecasting_v1",
        "trend_analysis": trend_data,
        "forecasting": forecast_data,
    }

    return forecaster.save_results(final_payload, prefix="analysis_results")


# ---------------------------------------------------------------------------
# 6.  CLI entry point
# ---------------------------------------------------------------------------
def cli() -> None:
    parser = argparse.ArgumentParser(
        description="SkillWave — Forecasting & Recommendation CLI"
    )
    parser.add_argument("--user-skills", nargs="+", default=[], metavar="SKILL",
                        help="Current skill list, e.g. --user-skills python sql")
    parser.add_argument("--title", type=str, metavar="TITLE",
                        help="Job title for salary prediction")
    parser.add_argument("--target-role", type=str, metavar="ROLE",
                        help="Target role for career path, e.g. 'data scientist'")
    parser.add_argument("--data-path", type=str, metavar="PATH",
                        help="Path to processed_data JSON (defaults to latest in data/)")
    parser.add_argument("--recommend", action="store_true",
                        help="Recommend next skills to learn")
    parser.add_argument("--salary", action="store_true",
                        help="Predict salary for --title + --user-skills")
    parser.add_argument("--career", action="store_true",
                        help="Suggest career path toward --target-role")
    parser.add_argument("--forecast", action="store_true",
                        help="Run the full trend + forecast pipeline")
    args = parser.parse_args()

    if args.recommend:
        recs = recommend_skills(args.user_skills, data_path=args.data_path)
        print("Recommended skills:")
        for r in recs:
            print(f"  {r['skill']:25s}  score={r['score']:.2f}  in {r['in_jobs']} similar jobs")

    if args.salary and args.title:
        sal = predict_salary(args.title, args.user_skills, data_path=args.data_path)
        print(f"Predicted salary for '{args.title}': {sal}")

    if args.career:
        path = suggest_career_path(
            args.user_skills, args.target_role, data_path=args.data_path
        )
        print(f"Career path → {path['target_role']}")
        print(f"  Role recognised : {path['role_recognised']}")
        print(f"  Completion      : {path['completion_pct']}%")
        print(f"  Already have    : {path['already_have']}")
        print(f"  Still need      : {path['missing_skills']}")

    if args.forecast:
        out = run_full_pipeline(data_path=args.data_path if args.data_path else None)
        print(f"Pipeline complete. Results saved to: {out}")


if __name__ == "__main__":
    cli()