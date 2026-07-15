<div align="center">

# SkillWave
### AI-Powered Job Intelligence & Skill Demand Forecasting Platform

[![Frontend CI/CD](https://img.shields.io/badge/Frontend-React%2018%20%7C%20Vite%20%7C%20Tailwind-61DAFB?style=for-the-badge&logo=react)](skillwave-frontend)
[![Backend CI/CD](https://img.shields.io/badge/Backend-Flask%203.0%20%7C%20Python%203.10+-3776AB?style=for-the-badge&logo=python)](skillwave-backend)
[![AI Pipeline](https://img.shields.io/badge/AI%20Pipeline-NLP%20%7C%20Data%20Mining-FF6F00?style=for-the-badge&logo=scikit-learn)](Project_core_files)
[![Docker](https://img.shields.io/badge/Docker-Enabled-2496ED?style=for-the-badge&logo=docker)](docker-compose.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)

*An advanced full-stack intelligence platform that mines job boards and GitHub repositories, extracts technical skills using deep NLP pipelines, forecasts market demand, and visualizes career insights.*

Built for **Web Information & Mining (WI&M) Course — Semester 6**

---

</div>

## Overview

**SkillWave** bridges the gap between raw labor market data and actionable career intelligence. By combining multi-platform web scraping (Indeed, LinkedIn, GitHub) with a custom NLP extraction engine, SkillWave identifies trending technical skills, quantifies industry demand, and offers personalized skill gap analysis for software engineers, data scientists, and students.

---

## Key Features

### 1. Multi-Platform Data Mining Pipeline
- **Automated Harvesters:** Selenium and HTTP-based scrapers tailored for job postings and GitHub developer activity.
- **Title & Role Recovery:** Intelligent URL parsing and heuristic role recovery for incomplete listings.
- **Clean Structured Datasets:** Automated sanitation and normalization into structured JSON/SQL formats.

### 2. High-Precision NLP Skill Extractor
- **218+ Technical Skills & 70+ Aliases:** Extracted across 13 core categories (Data Science, Cloud/DevOps, Frontend, Backend, AI/ML, Cybersecurity, etc.).
- **Context-Aware Extraction:** Uses regex with lookbehind and lookahead boundaries to distinguish ambiguous terms (e.g., *Go* vs *Golang*, *R* vs general characters).
- **Role-to-Skill Inference:** Automatically infers baseline skills from job titles when descriptions are sparse.

### 3. Real-Time Market Analytics & Visualizations
- **Skill Demand Coverage:** Accurate demand percentages computed across thousands of listings.
- **Jobs vs. Open Source Correlation:** Compares industry job requirements against what developers are actively building on GitHub.
- **Interactive Visualizations:** Dynamic charts built with Recharts and publication-quality Python visualizers.

### 4. Personalized Skill Gap Analysis
- **Profile Matching:** Compare your personal skill stack against target job roles.
- **Missing Skill Prioritization:** Highlights high-impact missing skills sorted by real-world market demand.

---

## System Architecture

```mermaid
graph TD
    subgraph Data Mining Layer
        A1[Indeed Scraper<br/>Selenium] --> M[Mining Orchestrator]
        A2[LinkedIn Scraper<br/>Selenium] --> M
        A3[GitHub Scraper<br/>REST API] --> M
    end

    M --> D1[(Raw Data JSON/SQL)]

    subgraph NLP Processing Layer
        D1 --> N1[Regex Lookbehind Engine]
        N1 --> N2[Alias Resolver & Role Inference]
        N2 --> N3[218+ Skills across 13 Categories]
    end

    N3 --> D2[(Processed Analytics DB)]

    subgraph Full-Stack Web App
        D2 --> B1[Flask 3.0 REST API]
        B1 --> F1[React 18 + Vite SPA]
        F1 --> U1[User Dashboard & Analytics UI]
    end
```

---

## Technology Stack

| Layer | Technologies Used |
| :--- | :--- |
| **Frontend** | React 18, TypeScript, Vite, Tailwind CSS, Framer Motion, Recharts, Zustand |
| **Backend API** | Python 3.10+, Flask 3.0, SQLAlchemy ORM, Flask-JWT-Extended, REST API |
| **Data Mining & NLP** | Selenium, Requests, Regex Engine, Pandas, NumPy, Matplotlib, Seaborn |
| **DevOps & Tools** | Docker, Docker Compose, Automated Python Startup Scripts (`startup.py`) |

---

## Repository Structure

```text
SkillWave/
├── skillwave-frontend/              # React 18 + TypeScript + Vite Frontend App
│   ├── src/
│   │   ├── components/              # Reusable UI & Chart Components
│   │   ├── pages/                   # Dashboard, Search, Analytics & Profile Pages
│   │   └── services/                # API Client & State Management
│   └── package.json
│
├── skillwave-backend/               # Flask 3.0 RESTful Backend Service
│   ├── app/
│   │   ├── models/                  # SQLAlchemy ORM Models
│   │   ├── routes/                  # Auth, Jobs, Analytics & User Endpoints
│   │   └── services/                # Business Logic & NLP Integration
│   ├── run.py                       # Server Entrypoint
│   └── requirements.txt
│
├── Project_core_files/              # Core AI/NLP & Mining Pipeline
│   ├── src/                         # Scrapers, Extractor & Visualizers
│   ├── data/                        # Processed Datasets & Chart Outputs
│   └── PROJECT_PIPELINE.md          # In-Depth Pipeline Documentation
│
├── Documents/                       # Project Reports & Presentations
│   ├── Patent_document.docx
│   └── SkillWave_WIM_Guideline_Presentation.pptx
│
├── startup.py / startup.bat         # Automated Local Setup & Launcher Script
└── docker-compose.yml               # Docker Container Orchestration
```

---

## Getting Started

### Option 1: Automated Local Launch (Windows — Recommended)

SkillWave includes an automated launcher that configures virtual environments, installs Python and Node dependencies, and starts both servers simultaneously.

```cmd
# 1. Clone the repository
git clone https://github.com/your-username/SkillWave.git
cd SkillWave

# 2. Run the automated setup and launcher
startup.bat
```
*Once launched, your browser will open automatically:*
- **Frontend Dashboard:** [http://localhost:3000](http://localhost:3000)
- **Backend API Server:** [http://localhost:5000/api](http://localhost:5000/api)

---

### Option 2: Docker Compose (All Operating Systems)

If Docker is installed, you can launch the entire stack using:

```bash
docker-compose up --build -d
```

---

### Option 3: Manual Local Development Setup

#### Backend Setup (Flask API)
```bash
cd skillwave-backend
python -m venv venv

# On Windows:
venv\Scripts\activate
# On macOS / Linux:
source venv/bin/activate

pip install -r requirements.txt
python run.py
```

#### Frontend Setup (React Application)
```bash
cd skillwave-frontend
npm install
npm run dev
```

---

## Core API Endpoints

### Authentication (`/api/auth`)
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/auth/register` | Register a new user profile |
| `POST` | `/api/auth/login` | Authenticate and receive a JWT access token |
| `POST` | `/api/auth/refresh` | Refresh an expired access token |

### Job Intelligence (`/api/jobs`)
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/jobs` | Retrieve all job postings with pagination |
| `POST` | `/api/jobs/search` | Search jobs by skills, role, location, or salary range |
| `GET` | `/api/jobs/:id` | Fetch complete details for a specific job posting |

### Analytics & Insights (`/api/analytics`)
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/analytics/skills` | Retrieve global skill demand coverage percentages |
| `GET` | `/api/analytics/trending` | Top trending technical skills across job boards |
| `POST` | `/api/analytics/skill-gap` | Compute personalized skill gap against a target role |

---

## Contributors

<table>
<tr align="center">
<td>

<a href="https://github.com/JaishreeGandhi">
<img src="https://github.com/JaishreeGandhi.png?size=120" width="120px;" alt="Jaishree Gandhi"/><br/>
<b>Jaishree Gandhi</b>
</a>

</td>

<td>

<a href="https://github.com/Manish-0405">
<img src="https://github.com/Manish-0405.png?size=120" width="120px;" alt="Manish Kumar Choudhary"/><br/>
<b>Manish Kumar Choudhary</b>
</a>

</td>

<td>

<a href="https://github.com/Pulkit230405">
<img src="https://github.com/Pulkit230405.png?size=120" width="120px;" alt="Pulkit Jain"/><br/>
<b>Pulkit Jain</b>
</a>

</td>
</tr>
</table>
---

## License

This project is open-sourced under the **MIT License**. See the [LICENSE](LICENSE) file for details.

---

<div align="center">
<b>Developed by the SkillWave Team</b><br/>
<sub>Web Information & Mining Course Project — 2026</sub>
</div>
