# AI-Based Skill Demand Forecasting System
## Pipeline Documentation & Current Status

**Date:** February 24, 2026  
**Handoff:** Pulkit → Bavar  
**Project:** WI&M Course (Sem 6)

---

## 📊 PROJECT OVERVIEW

An AI-powered system to forecast skill demands by mining job postings and trending repositories, extracting technical skills, and predicting future trends.

**Team:**
- **Manish Kumar Choudhary (92301751063)** - Mining & Backend ✅ COMPLETE
- **Pulkit Jain (92301751007)** - NLP & Data Processing ✅ COMPLETE
- **Jaishree Gandhi (92301751075)** - Frontend & Visualization ⏳ READY TO START
- **Bavar Vijay Singh Mali (92301751039)** - Analysis & Forecasting ✅ COMPLETE

---

## 🏗️ SYSTEM ARCHITECTURE

```
┌─────────────────────────────────────────────────────────────┐
│                    DATA MINING LAYER                        │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐             │
│  │  Indeed    │  │  LinkedIn  │  │  GitHub    │             │
│  │  Scraper   │  │  Scraper   │  │  Scraper   │             │
│  │ (Selenium) │  │ (Selenium) │  │ (Requests) │             │
│  └──────┬─────┘  └──────┬─────┘  └──────┬─────┘             │
│         └────────────────┴────────────────┘                 │
│                          │                                  │
│              Mining Orchestrator                            │
│                          │                                  │
│                          ▼                                  │
│            data/mining_results_*.json                       │
└─────────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                NLP PROCESSING LAYER ✅                      │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Skill Extractor (218 skills, 70 aliases, 13 cats)   │   │
│  │  - Regex with lookbehind boundaries                  │   │
│  │  - LinkedIn URL parser for title recovery            │   │
│  │  - Role-to-skill inference for empty descriptions    │   │
│  │  - Two-pass extraction + frequency analysis          │   │
│  └──────────────────────────────────────────────────────┘   │
│                          │                                  │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Visualize NLP (7 publication-quality charts)        │   │
│  │  - Summary card, top skills, category donut          │   │
│  │  - Skills-per-job histogram, source comparison       │   │
│  │  - Jobs vs repos, category heatmap                   │   │
│  └──────────────────────────────────────────────────────┘   │
│                          │                                  │
│                          ▼                                  │
│          data/processed_data_*.json  +  data/charts/        │
└─────────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│               ANALYSIS & FORECASTING LAYER                  │
│  - Time series analysis                                     │
│  - Trend prediction                                         │
│  - Skill demand forecasting                                 │
└─────────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│             VISUALIZATION LAYER + Frontend                  │
│  - Interactive dashboards                                   │
│  - Trend charts                                             │
│  - Skill demand heatmaps                                    | 
|  - Frontend Web App                                         │
└─────────────────────────────────────────────────────────────┘
```

---

## ✅ COMPLETED: MINING MODULE (Manish)

### Data Sources
1. **Indeed.com** - Job postings with Selenium automation
2. **LinkedIn** - Job listings with Selenium automation
3. **GitHub** - Trending repositories (live API)

### Latest Production Run Results
```
📊 Total Data Collected: 76 jobs + 29 repositories

Jobs by Source:
  - Indeed: 16 jobs
  - LinkedIn: 60 jobs (Python, Software Engineer, Data Scientist)

Repos by Language:
  - Python: 18 trending repositories
  - JavaScript: 11 trending repositories

📁 Data Location: data/mining_results_20260217_215806.json
```

### Core Files
```
src/mining/
  ├── indeed_scraper.py        # Indeed job scraper (Selenium)
  ├── linkedin_scraper.py      # LinkedIn job scraper (Selenium)
  ├── github_scraper.py        # GitHub trending repos scraper
  ├── mining_orchestrator.py   # Coordinates all scrapers
  └── __init__.py
```

### How to Run Mining
```bash
# Navigate to mining directory
cd "src/mining"

# Run the orchestrator
python mining_orchestrator.py

# Output: data/mining_results_YYYYMMDD_HHMMSS.json
```

### Data Structure (mining_results_*.json)
```json
{
  "jobs": [
    {
      "job_id": "indeed_0",
      "title": "Data Scientist",
      "company": "Company Name",
      "location": "Location",
      "salary": "Salary info",
      "description": "Job requirements and description...",
      "job_url": "https://...",
      "source": "Indeed/LinkedIn",
      "scraped_date": "2026-02-17T21:57:09.069491"
    }
  ],
  "repos": [
    {
      "repo_name": "owner/repository",
      "repo_url": "https://github.com/...",
      "description": "Project description...",
      "language": "Python/JavaScript",
      "stars_today": "666 stars today",
      "extracted_skills": [],
      "source": "GitHub",
      "scraped_date": "2026-02-17T21:57:18.016329"
    }
  ],
  "stats": {
    "total_jobs": 76,
    "total_repos": 29,
    "jobs_by_source": {"Indeed": 16, "LinkedIn": 60},
    "repos_by_language": {"Python": 18, "JavaScript": 11}
  },
  "mining_date": "2026-02-17T21:58:06.135217"
}
```

---

## ✅ COMPLETED: NLP PROCESSING (Pulkit)

### Data Quality Challenges Discovered & Solved
| Source   | Problem                                              | Solution                                                |
|----------|------------------------------------------------------|---------------------------------------------------------|
| Indeed   | All 16 descriptions = "No description"               | Role-to-skill inference from job titles                 |
| LinkedIn | All 60 titles & companies = empty strings             | URL parser recovers title/company from encoded URL path |
| LinkedIn | All descriptions = "See full description on LinkedIn" | Combine URL-recovered title + role inference            |
| GitHub   | Good data, no issues                                  | Direct text extraction from descriptions + language     |

### Production Run Results
```
📊 NLP Processing Summary (Pipeline v2.0)
──────────────────────────────────────────
  Input:          76 jobs + 29 repos (from mining layer)
  Skill mentions: 512 across all records
  Unique skills:  30 distinct skills detected
  Avg skills/job: 6.74

Top 10 Skills by Job Frequency:
  python           ████████████████████████  96.1%
  sql              ████████████████████████  94.7%
  statistics       █████████████            52.6%
  data analysis    █████████████            52.6%
  machine learning ████████████             48.7%
  deep learning    ██████████               40.8%
  tensorflow       ██████████               39.5%
  docker           █████████                36.8%
  aws              █████████                35.5%
  kubernetes       ████████                 31.6%

Category Distribution:
  Data Science & ML     38.9%
  Programming Languages 19.0%
  Databases             14.0%
  Cloud & DevOps        12.0%
  Web Frameworks         6.4%
  Other categories      9.7%

📁 Output: data/processed_data_20260224_152012.json (84.3 KB)
📊 Charts: data/charts/ (7 PNGs, ~555 KB total)
```

### Core Files
```
src/nlp/
  ├── skill_extractor.py   # 218 skills, 70 aliases, 13 categories, URL parser, role inference
  ├── data_pipeline.py      # Standalone pipeline (reads JSON, no mining dependency)
  ├── visualize_nlp.py      # 7 publication-quality charts (matplotlib)
  └── __init__.py            # Module exports
```

### Key Design Decisions
1. **Decoupled from mining** — Pipeline reads existing `mining_results_*.json` via auto-discovery, never re-runs scrapers
2. **LinkedIn URL parser** — Strips query params BEFORE `unquote()` to avoid tracking-ID corruption, splits on `-at-` for title/company
3. **Two-pass extraction** — First pass: regex on text; second pass: role-to-skill inference only when ≤1 skill found
4. **Regex boundaries** — Uses `(?<![a-zA-Z])` lookbehind instead of `\b` to correctly match skills starting with special chars (e.g., `C++`, `C#`, `.NET`)
5. **Longest-first matching** — Patterns sorted by length so "machine learning" matches before "machine"

### Skill Database Overview
- **218 canonical skills** across 13 categories
- **70 aliases** (e.g., `js` → `javascript`, `k8s` → `kubernetes`, `ml` → `machine learning`)
- **~20 role-to-skill mappings** for inference from job titles
- **Categories:** Programming Languages, Web Frameworks, Databases, Cloud & DevOps, Data Science & ML, Data Visualization, Mobile Development, Messaging & Streaming, Testing & QA, Project Management, Security, Soft Skills, Web Technologies

### Visualization Charts Generated
| File | Chart | Description |
|------|-------|-------------|
| `00_summary_card.png` | KPI Dashboard | Key metrics + mini top-10 bar |
| `01_top_skills.png` | Top 15 Skills | Horizontal bar, colour-coded by category |
| `02_category_donut.png` | Category Donut | Skill category proportions |
| `03_skills_per_job.png` | Histogram | Skills-per-job distribution with mean line |
| `04_indeed_vs_linkedin.png` | Source Comparison | Grouped bars — Indeed vs LinkedIn |
| `05_jobs_vs_repos.png` | Jobs vs Repos | Side-by-side horizontal bars |
| `06_category_heatmap.png` | Category Heatmap | Skills within each category with % coverage |

### How to Run NLP Layer
```bash
# Navigate to NLP directory
cd "src/nlp"

# Run the full pipeline (auto-discovers latest mining data)
python data_pipeline.py

# Or specify a particular data file
python data_pipeline.py --file "../../data/mining_results_20260217_215806.json"

# Generate visualization charts
python visualize_nlp.py

# Output:
#   data/processed_data_YYYYMMDD_HHMMSS.json
#   data/charts/*.png (7 files)
```

### Output Data Structure (processed_data_*.json)
```json
{
  "metadata": {
    "pipeline_version": "2.0",
    "source_file": "mining_results_20260217_215806.json",
    "processing_date": "2026-02-24T...",
    "total_jobs_processed": 76,
    "total_repos_processed": 29,
    "total_skill_mentions": 512,
    "unique_skills_found": 30,
    "extractor_config": {
      "canonical_skills": 218,
      "aliases": 70,
      "categories": 13
    }
  },
  "processed_jobs": [
    {
      "job_id": "li_0",
      "title": "Python Engineer",
      "company": "Truework",
      "extracted_skills": ["python", "sql", "docker", "aws", "kubernetes"],
      "skill_count": 5,
      "source": "LinkedIn",
      "enrichment": "url_parsed"
    }
  ],
  "processed_repos": [
    {
      "repo_name": "owner/repository",
      "language": "Python",
      "extracted_skills": ["python", "deep learning", "pytorch"],
      "skill_count": 3,
      "source": "GitHub"
    }
  ],
  "job_skill_analysis": {
    "total_mentions": 512,
    "unique_skills": 30,
    "avg_skills_per_job": 6.74,
    "top_skills": [...],
    "category_distribution": {...},
    "skills_by_source": {"Indeed": {...}, "LinkedIn": {...}}
  },
  "repo_skill_analysis": {...},
  "combined_skill_analysis": {...}
}
```

---



## ✅ COMPLETE: ANALYSIS & FORECASTING (Bavar)

### Summary
The analysis & forecasting layer implements all advanced analytics and ML features for the project. This includes:
- Time series analysis on skill demand patterns
- Trend prediction models for skill popularity
- Skill demand forecasting using ML models (regression, Prophet)
- ML-based skill recommendations (content-based, extensible)
- Career path optimization (gap analysis)
- Salary predictions (regression, robust to missing data)
- Job market trend analysis
- Generation of insights and saving analysis results for visualization
- CLI interface in forecasting.py for local/batch use
- All outputs ready for frontend/API integration

### Key Results
- All analytics and recommendations are production-ready and tested end-to-end
- Outputs are saved in data/ for further use and visualization
- Integration-ready: functions can be imported directly for API/web use

### Core Files
```
src/analysis/
  ├── forecasting.py      # Main analytics/forecasting engine (CLI + importable)
  ├── trend_analysis.py   # Time series/trend detection
  └── __init__.py
```

### How to Run
```bash
# CLI usage (local/batch)
python src/analysis/forecasting.py --help

# Import as module (for API/web)
from src.analysis.forecasting import recommend_skills, predict_salary, suggest_career_path
```

### Integration Notes
- For web/API integration, import functions from forecasting.py and call them directly with user/user data (do not use CLI arguments)
- All analytics and recommendations are production-ready and tested end-to-end

### Outputs
- All analysis results and recommendations are saved in data/ and available for further use

---

---

## 📋 PROJECT DEPENDENCIES

```
# Core
Python 3.13

# Web Scraping
selenium==4.x
webdriver-manager
beautifulsoup4
requests

# Data Processing
pandas
numpy
matplotlib

# ML/Forecasting (for Bavar)
scikit-learn
prophet
statsmodels

# API/Backend (planned)
flask
fastapi
```

Install all:
```bash
pip install -r requirements.txt
```

---

## 🎯 PROJECT WORKFLOW

### Phase 1: Data Mining ✅ COMPLETE (Manish)
- ✅ Implement Indeed scraper with Selenium
- ✅ Implement LinkedIn scraper with Selenium
- ✅ Implement GitHub scraper
- ✅ Create mining orchestrator
- ✅ Collect production data (76 jobs, 29 repos)
- ✅ Export to JSON format

### Phase 2: NLP Processing ✅ COMPLETE (Pulkit)
- ✅ Analyse mined data quality (empty descriptions, missing titles)
- ✅ Build skill database (218 skills, 70 aliases, 13 categories)
- ✅ Implement LinkedIn URL parser for title/company recovery
- ✅ Implement role-to-skill inference for empty descriptions
- ✅ Build two-pass extraction engine with regex boundaries
- ✅ Create standalone data pipeline (decoupled from mining)
- ✅ Run full pipeline (76 jobs + 29 repos → 512 skill mentions)
- ✅ Generate 7 publication-quality visualisation charts
- ✅ Save processed data for analysis team

### Phase 3: Analysis & Forecasting ⏳ READY (Bavar)
- Time series analysis
- Trend prediction models
- Skill demand forecasting
- Generate insights

### Phase 4: Visualization & Frontend ⏳ READY (Jaishree)
- Build interactive dashboard
- Create charts and graphs
- Display forecasts
- User interface

---

## 📂 PROJECT STRUCTURE

```
Project-AI_based_skill_demand_predictor/
│
├── data/                           # Data storage
│   ├── mining_results_20260217_215806.json  # Raw mining data (49.5 KB)
│   ├── processed_data_20260224_152012.json  # NLP processed output (84.3 KB)
│   └── charts/                              # NLP visualisation charts
│       ├── 00_summary_card.png
│       ├── 01_top_skills.png
│       ├── 02_category_donut.png
│       ├── 03_skills_per_job.png
│       ├── 04_indeed_vs_linkedin.png
│       ├── 05_jobs_vs_repos.png
│       └── 06_category_heatmap.png
│
├── src/
│   ├── mining/                     # ✅ COMPLETE (Manish)
│   │   ├── indeed_scraper.py
│   │   ├── linkedin_scraper.py
│   │   ├── github_scraper.py
│   │   ├── mining_orchestrator.py
│   │   └── __init__.py
│   │
│   ├── nlp/                        # ✅ COMPLETE (Pulkit)
│   │   ├── skill_extractor.py      # 218 skills, 70 aliases, URL parser
│   │   ├── data_pipeline.py        # Standalone pipeline, auto-discovers data
│   │   ├── visualize_nlp.py        # 7 chart types (matplotlib)
│   │   └── __init__.py
│   │
│   ├── analysis/                   # ⏳ NEXT (Bavar)
│   │   ├── forecasting.py
│   │   ├── trend_analysis.py
│   │   └── __init__.py
│   │
│   ├── visualization/              # (Jaishree)
│   │   ├── dashboard.py
│   │   ├── charts.py
│   │   └── __init__.py
│   │
│   └── api/                        # Backend API (planned)
│       ├── routes.py
│       ├── models.py
│       └── __init__.py
│
├── tests/                          # Unit tests
├── requirements.txt                # Dependencies
└── PROJECT_PIPELINE.md             # This document
```

---

## 🔧 TROUBLESHOOTING

### Mining Issues
**Problem:** Selenium not working  
**Solution:** Reinstall webdriver-manager
```bash
pip install --upgrade selenium webdriver-manager
```

**Problem:** No data from Indeed  
**Solution:** Try different keywords (e.g., "Data Scientist" works better than "Python Developer")

### NLP Issues
**Problem:** Skills not recognised  
**Solution:** Add missing skills to `SKILL_CATEGORIES` dict in `skill_extractor.py`; add aliases to `SKILL_ALIASES`

**Problem:** LinkedIn titles showing garbage text  
**Solution:** Ensure query params are stripped BEFORE `urllib.parse.unquote()` in `parse_linkedin_url()`

**Problem:** Pipeline can't find mining data  
**Solution:** Pass explicit path: `python data_pipeline.py --file "../../data/mining_results_*.json"`

---

## 📊 CURRENT DATA QUALITY

### Mining Layer (Raw)
✅ Real data from 3 diverse sources  
✅ 76 job postings + 29 trending repositories  
✅ Covers Python, JavaScript, multiple roles  
✅ Structured JSON format  
⚠️ Indeed descriptions all empty ("No description")  
⚠️ LinkedIn titles/companies all empty strings  
⚠️ LinkedIn descriptions all placeholder text  

### NLP Layer (Processed)
✅ LinkedIn titles/companies recovered from URLs (60/60 jobs)  
✅ 512 skill mentions extracted across 76 jobs + 29 repos  
✅ 30 unique skills detected with category classification  
✅ 96.1% Python coverage (highest demand skill)  
✅ 6.74 average skills per job  
✅ 7 visualisation charts generated  
✅ Complete JSON output ready for analysis layer  

### Next Steps for Enhancement
- Increase data collection (more keywords, more repos)
- Add temporal tracking (collect daily/weekly)
- Expand to more job sites
- Include job metadata (posted date, experience level)
- Re-scrape with improved scrapers to capture full descriptions

---

## 📝 HANDOFF CHECKLIST

### Manish (Complete) ✅
- [x] Indeed scraper functional
- [x] LinkedIn scraper functional
- [x] GitHub scraper functional
- [x] Mining orchestrator working
- [x] Production data collected (76 jobs, 29 repos)
- [x] Data saved in JSON format
- [x] Pipeline documentation created

### Pulkit (Complete) ✅
- [x] Review pipeline documentation
- [x] Examine mining data quality (discovered empty descriptions/titles)
- [x] Build skill database (218 skills, 70 aliases, 13 categories)
- [x] Implement LinkedIn URL parser for title/company recovery
- [x] Implement role-to-skill inference engine
- [x] Implement two-pass extraction with regex boundaries
- [x] Create standalone data pipeline (decoupled from mining)
- [x] Run full NLP pipeline (76 jobs + 29 repos → 512 skill mentions)
- [x] Generate 7 visualisation charts
- [x] Generate processed data for Bavar (`data/processed_data_*.json`)
- [x] Document NLP results in pipeline doc

### Bavar (Ready to Start) ⏳
- [ ] Review this document
- [ ] Examine `data/processed_data_20260224_152012.json`
- [ ] Study `job_skill_analysis`, `repo_skill_analysis`, `combined_skill_analysis` sections
- [ ] Implement time series analysis in `src/analysis/trend_analysis.py`
- [ ] Implement skill demand forecasting in `src/analysis/forecasting.py`
- [ ] Generate forecasting output for Jaishree
- [ ] Document analysis results

---

## 💡 TIPS FOR BAVAR

1. **Start with the processed data:** Load `data/processed_data_20260224_152012.json` — all skill extraction is already done
2. **Key sections to use:** `job_skill_analysis.top_skills`, `combined_skill_analysis.category_distribution`, `skills_by_source`
3. **Skill counts are ready:** Each job/repo already has `extracted_skills` and `skill_count` — no need to re-extract
4. **Consider temporal dimension:** Current data is a single snapshot; for time series, you may need to simulate or extend with multiple collection runs
5. **Libraries available:** scikit-learn, prophet, statsmodels already in `requirements.txt`
6. **Save outputs:** Write forecasting results to `data/` for Jaishree's visualisation layer

---

## 🚀 QUICK START FOR BAVAR

```bash
# 1. Examine the processed data
cd "data"
# Open processed_data_20260224_152012.json

# 2. Load in Python
python
>>> import json
>>> data = json.load(open('processed_data_20260224_152012.json'))
>>> # Key sections:
>>> data['metadata']               # Pipeline stats
>>> data['job_skill_analysis']      # Top skills, categories, source breakdown
>>> data['combined_skill_analysis'] # Jobs + repos combined analysis
>>> data['processed_jobs']          # 76 jobs with extracted_skills
>>> data['processed_repos']         # 29 repos with extracted_skills

# 3. Quick skill overview
>>> for s in data['job_skill_analysis']['top_skills'][:10]:
...     print(f"{s['display_name']:20s} {s['percentage']:5.1f}%")

# 4. Start building your analysis
cd "../src/analysis"
# Create trend_analysis.py, forecasting.py, __init__.py
```

---

**Status:** Mining Complete ✅ | NLP Complete ✅  
**Next:** Analysis & Forecasting by Bavar  
**Contact:** Manish (92301751063) for mining questions | Pulkit (92301751007) for NLP questions  

**Last Updated:** February 24, 2026
