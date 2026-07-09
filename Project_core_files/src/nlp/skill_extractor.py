"""
Skill Extractor — NLP Layer
============================
Extracts technical skills from job postings, repository descriptions, and
URL slugs. Supports:

  1. Direct text matching against a 200+ categorised skill database.
  2. Alias resolution  (e.g. "js" → "javascript", "k8s" → "kubernetes").
  3. LinkedIn URL-slug parsing  (decodes job title & company from the URL).
  4. Role-based skill inference  ("Data Scientist" ⟹ python, sql, …).

Design decisions
----------------
* Every skill is stored internally in **lowercase** for deterministic
  matching, but a *display_name* map keeps the canonical human-friendly
  form (e.g. "javascript" → "JavaScript").
* Skills are grouped into **categories** so downstream analysis can answer
  questions like "what % of jobs require cloud skills?"
* A two-pass approach is used:
      Pass 1 – direct regex matching on available text.
      Pass 2 – role inference, applied ONLY when Pass 1 yields ≤ 1 skill,
               so we never "hallucinate" skills for jobs that already have
               rich descriptions.
"""

import re
import logging
from typing import Dict, List, Optional, Set, Tuple
from collections import Counter
from urllib.parse import unquote

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


# ────────────────────────────────────────────────────────────────────────────
# 1.  SKILL DATABASE  (categorised)
# ────────────────────────────────────────────────────────────────────────────
SKILL_CATEGORIES: Dict[str, List[str]] = {
    "Programming Languages": [
        "Python", "Java", "JavaScript", "TypeScript", "C++", "C#", "C",
        "Go", "Rust", "Ruby", "PHP", "Swift", "Kotlin", "Scala", "R",
        "MATLAB", "Perl", "Lua", "Dart", "Elixir", "Haskell", "Clojure",
        "Objective-C", "Shell", "Bash", "PowerShell", "Solidity", "COBOL",
        "Fortran", "Julia", "Groovy", "Visual Basic",
    ],
    "Web Frameworks & Libraries": [
        "React", "Angular", "Vue.js", "Svelte", "Next.js", "Nuxt.js",
        "Node.js", "Express.js", "Django", "Flask", "FastAPI",
        "Spring Boot", "Spring", "ASP.NET", ".NET", "Ruby on Rails",
        "Laravel", "Symfony", "jQuery", "Bootstrap", "Tailwind CSS",
        "Redux", "GraphQL", "REST API", "Gatsby", "Remix",
    ],
    "Web Technologies": [
        "HTML", "CSS", "SASS", "LESS", "WebSocket", "OAuth", "JWT",
        "Webpack", "Vite", "Babel",
    ],
    "Databases": [
        "SQL", "MySQL", "PostgreSQL", "MongoDB", "Redis", "Oracle",
        "SQLite", "Cassandra", "DynamoDB", "Neo4j", "Elasticsearch",
        "MariaDB", "CouchDB", "Firebase", "Supabase", "SQL Server",
        "Snowflake", "BigQuery", "Redshift",
    ],
    "Cloud & DevOps": [
        "AWS", "Azure", "GCP", "Docker", "Kubernetes", "Jenkins",
        "Git", "GitHub", "GitLab", "CI/CD", "Terraform", "Ansible",
        "Linux", "Unix", "Nginx", "Apache", "Heroku", "Vercel",
        "Netlify", "CloudFormation", "Pulumi", "Vagrant", "Chef",
        "Puppet", "ArgoCD", "Helm", "Prometheus", "Grafana",
        "Datadog", "New Relic", "ELK Stack",
    ],
    "Data Science & ML": [
        "Machine Learning", "Deep Learning", "TensorFlow", "PyTorch",
        "Keras", "Scikit-learn", "Pandas", "NumPy", "Matplotlib",
        "Seaborn", "NLP", "Computer Vision", "Neural Networks",
        "Data Analysis", "Statistics", "Data Mining", "Data Modeling",
        "Feature Engineering", "MLOps", "XGBoost", "LightGBM",
        "Random Forest", "SVM", "Regression", "Classification",
        "Clustering", "Reinforcement Learning", "Generative AI",
        "LLM", "Hugging Face", "OpenCV", "spaCy", "NLTK",
        "Apache Spark", "PySpark", "Hadoop", "Hive", "Airflow",
        "dbt", "ETL", "Data Warehousing", "Data Pipeline",
    ],
    "Data Visualization": [
        "Tableau", "Power BI", "Looker", "D3.js", "Plotly",
        "Grafana", "Metabase", "Superset",
    ],
    "Mobile Development": [
        "React Native", "Flutter", "SwiftUI", "Jetpack Compose",
        "Xamarin", "Ionic", "Android", "iOS",
    ],
    "Messaging & Streaming": [
        "Kafka", "RabbitMQ", "Celery", "ZeroMQ", "Apache Flink",
    ],
    "Testing & QA": [
        "Selenium", "Cypress", "Jest", "Mocha", "PyTest", "JUnit",
        "TestNG", "Postman", "SonarQube",
    ],
    "Project Management & Methodologies": [
        "Agile", "Scrum", "Kanban", "JIRA", "Confluence", "Trello",
        "Microservices", "Monorepo", "Design Patterns", "TDD", "BDD",
        "DevOps", "SRE", "System Design",
    ],
    "Security": [
        "Cybersecurity", "Penetration Testing", "OWASP", "SSL",
        "Encryption", "IAM", "SOC", "SIEM",
    ],
    "Soft Skills": [
        "Problem Solving", "Communication", "Team Collaboration",
        "Leadership", "Critical Thinking", "Time Management",
        "Mentoring",
    ],
}


# ────────────────────────────────────────────────────────────────────────────
# 2.  ALIAS MAP  (common abbreviations / alternate spellings → canonical)
# ────────────────────────────────────────────────────────────────────────────
SKILL_ALIASES: Dict[str, str] = {
    "js":           "javascript",
    "ts":           "typescript",
    "py":           "python",
    "golang":       "go",
    "c sharp":      "c#",
    "csharp":       "c#",
    "cpp":          "c++",
    "node":         "node.js",
    "nodejs":       "node.js",
    "express":      "express.js",
    "expressjs":    "express.js",
    "vuejs":        "vue.js",
    "vue":          "vue.js",
    "nextjs":       "next.js",
    "nuxtjs":       "nuxt.js",
    "react.js":     "react",
    "reactjs":      "react",
    "angular.js":   "angular",
    "angularjs":    "angular",
    "postgres":     "postgresql",
    "mongo":        "mongodb",
    "k8s":          "kubernetes",
    "k8":           "kubernetes",
    "gke":          "kubernetes",
    "eks":          "kubernetes",
    "aks":          "kubernetes",
    "amazon web services": "aws",
    "google cloud": "gcp",
    "google cloud platform": "gcp",
    "microsoft azure": "azure",
    "ci cd":        "ci/cd",
    "cicd":         "ci/cd",
    "ml":           "machine learning",
    "dl":           "deep learning",
    "ai":           "generative ai",
    "artificial intelligence": "generative ai",
    "gen ai":       "generative ai",
    "genai":        "generative ai",
    "sklearn":      "scikit-learn",
    "sci-kit learn":"scikit-learn",
    "tf":           "tensorflow",
    "cv":           "computer vision",
    "nlp":          "nlp",
    "natural language processing": "nlp",
    "rails":        "ruby on rails",
    "ror":          "ruby on rails",
    "mssql":        "sql server",
    "ms sql":       "sql server",
    "elastic":      "elasticsearch",
    "dynamodb":     "dynamodb",
    "dynamo":       "dynamodb",
    "rest":         "rest api",
    "restful":      "rest api",
    "restful api":  "rest api",
    "tailwind":     "tailwind css",
    "sass":         "sass",
    "less":         "less",
    "dotnet":       ".net",
    "dot net":      ".net",
    "asp net":      "asp.net",
    "spring-boot":  "spring boot",
    "springboot":   "spring boot",
    "react-native": "react native",
    "flutter":      "flutter",
    "pytest":       "pytest",
    "powerbi":      "power bi",
    "tableau":      "tableau",
    "d3":           "d3.js",
    "huggingface":  "hugging face",
    "hf":           "hugging face",
}


# ────────────────────────────────────────────────────────────────────────────
# 3.  ROLE → IMPLIED SKILLS MAP  (used only when descriptions are empty)
# ────────────────────────────────────────────────────────────────────────────
ROLE_SKILL_MAP: Dict[str, List[str]] = {
    "data scientist": [
        "python", "sql", "machine learning", "statistics",
        "pandas", "numpy", "data analysis",
    ],
    "data analyst": [
        "sql", "python", "data analysis", "statistics",
        "tableau", "power bi",
    ],
    "data engineer": [
        "python", "sql", "apache spark", "etl",
        "data warehousing", "airflow", "aws",
    ],
    "machine learning engineer": [
        "python", "machine learning", "tensorflow", "pytorch",
        "docker", "mlops",
    ],
    "software engineer": [
        "python", "java", "git", "rest api",
        "sql", "docker", "agile",
    ],
    "backend engineer": [
        "python", "java", "sql", "rest api",
        "docker", "git",
    ],
    "frontend engineer": [
        "javascript", "react", "html", "css",
        "typescript", "git",
    ],
    "full stack engineer": [
        "javascript", "react", "node.js", "sql",
        "html", "css", "git", "rest api",
    ],
    "full stack developer": [
        "javascript", "react", "node.js", "sql",
        "html", "css", "git", "rest api",
    ],
    "python developer": [
        "python", "django", "flask", "rest api",
        "sql", "git", "docker",
    ],
    "python engineer": [
        "python", "django", "flask", "rest api",
        "sql", "git", "docker",
    ],
    "java developer": [
        "java", "spring boot", "sql", "rest api",
        "git", "docker",
    ],
    "devops engineer": [
        "docker", "kubernetes", "aws", "ci/cd",
        "terraform", "linux", "git", "jenkins",
    ],
    "cloud engineer": [
        "aws", "azure", "gcp", "docker",
        "kubernetes", "terraform", "linux",
    ],
    "ai engineer": [
        "python", "machine learning", "deep learning",
        "tensorflow", "pytorch", "llm", "generative ai",
    ],
    "ml engineer": [
        "python", "machine learning", "tensorflow", "pytorch",
        "docker", "mlops",
    ],
    "web developer": [
        "javascript", "html", "css", "react",
        "node.js", "git",
    ],
    "mobile developer": [
        "react native", "flutter", "javascript",
        "typescript", "git",
    ],
    "site reliability engineer": [
        "linux", "docker", "kubernetes", "aws",
        "prometheus", "grafana", "ci/cd", "python",
    ],
    "security engineer": [
        "cybersecurity", "linux", "python",
        "aws", "encryption",
    ],
}


# ═══════════════════════════════════════════════════════════════════════════
#  SKILL EXTRACTOR CLASS
# ═══════════════════════════════════════════════════════════════════════════
class SkillExtractor:
    """
    Production-grade skill extractor.

    Usage
    -----
    >>> ext = SkillExtractor()
    >>> ext.extract_skills_from_text("Python developer with React and Docker")
    ['python', 'react', 'docker']
    >>> ext.extract_skills_from_job({"title": "Data Scientist", "description": ""})
    {'title': 'Data Scientist', 'description': '', 'extracted_skills': [...], ...}
    """

    # ── Construction ──────────────────────────────────────────────────
    def __init__(self) -> None:
        # display_name: "javascript" → "JavaScript"
        self.display_name: Dict[str, str] = {}
        # category_of: "javascript" → "Programming Languages"
        self.category_of: Dict[str, str] = {}
        # set of all canonical lowercase skill names
        self.skill_set: Set[str] = set()
        # compiled regex patterns for multi-word skills (longest first)
        self._patterns: List[Tuple[re.Pattern, str]] = []

        self._build_database()
        logger.info(
            f"SkillExtractor initialised — "
            f"{len(self.skill_set)} canonical skills, "
            f"{len(SKILL_ALIASES)} aliases"
        )

    # ── Internal: build indexes ───────────────────────────────────────
    def _build_database(self) -> None:
        """Populate internal lookup structures from the category dict."""
        for category, skills in SKILL_CATEGORIES.items():
            for skill in skills:
                key = skill.lower()
                self.skill_set.add(key)
                self.display_name[key] = skill
                self.category_of[key] = category

        # Also index aliases → their canonical display names
        for alias, canonical in SKILL_ALIASES.items():
            if canonical in self.display_name:
                pass  # canonical is already indexed
            # Alias itself is NOT added to skill_set (only canonical is).

        # Build regex patterns — sort by length DESC so "machine learning"
        # is tried before "machine", "c++" before "c", etc.
        all_terms: List[str] = sorted(self.skill_set, key=len, reverse=True)
        for term in all_terms:
            escaped = re.escape(term)
            pattern = re.compile(r"(?<![a-zA-Z])" + escaped + r"(?![a-zA-Z])", re.IGNORECASE)
            self._patterns.append((pattern, term))

        # Same for aliases
        alias_terms = sorted(SKILL_ALIASES.keys(), key=len, reverse=True)
        for alias in alias_terms:
            escaped = re.escape(alias)
            pattern = re.compile(r"(?<![a-zA-Z])" + escaped + r"(?![a-zA-Z])", re.IGNORECASE)
            canonical = SKILL_ALIASES[alias]
            self._patterns.append((pattern, canonical))

    # ── Getters ───────────────────────────────────────────────────────
    def get_display_name(self, skill_key: str) -> str:
        """Return the human-friendly name for a lowercase skill key."""
        return self.display_name.get(skill_key, skill_key.title())

    def get_category(self, skill_key: str) -> str:
        """Return the category for a lowercase skill key."""
        return self.category_of.get(skill_key, "Other")

    # ══════════════════════════════════════════════════════════════════
    #  CORE EXTRACTION
    # ══════════════════════════════════════════════════════════════════

    def extract_skills_from_text(self, text: str) -> List[str]:
        """
        Extract skills from free-form text.

        Returns a deduplicated list of **lowercase** canonical skill names
        in the order they were first found.
        """
        if not text or not text.strip():
            return []

        found: List[str] = []
        seen: Set[str] = set()

        for pattern, canonical in self._patterns:
            if canonical in seen:
                continue
            if pattern.search(text):
                seen.add(canonical)
                found.append(canonical)

        return found

    # ── LinkedIn URL parser ───────────────────────────────────────────

    @staticmethod
    def parse_linkedin_url(url: str) -> Dict[str, str]:
        """
        Extract job title and company from a LinkedIn job URL slug.

        Example
        -------
        >>> SkillExtractor.parse_linkedin_url(
        ...     "https://www.linkedin.com/jobs/view/data-scientist-at-netflix-4372081349"
        ... )
        {'title': 'Data Scientist', 'company': 'Netflix'}
        """
        result: Dict[str, str] = {"title": "", "company": ""}
        if not url or "linkedin.com" not in url:
            return result

        try:
            # IMPORTANT: strip query params BEFORE unquoting so that
            # percent-encoded slashes (%2F) in tracking IDs don't
            # corrupt the path split.
            url_clean = url.split("?")[0]
            path = unquote(url_clean).rstrip("/")
            slug = path.split("/")[-1]

            # Remove trailing numeric ID  (e.g. "-4372081349")
            slug = re.sub(r"-\d{5,}$", "", slug)

            # Split on "-at-" to separate title from company
            if "-at-" in slug:
                parts = slug.rsplit("-at-", 1)
                title_slug = parts[0]
                company_slug = parts[1] if len(parts) > 1 else ""

                result["title"] = title_slug.replace("-", " ").strip().title()
                result["company"] = company_slug.replace("-", " ").strip().title()
            else:
                result["title"] = slug.replace("-", " ").strip().title()
        except Exception:
            pass

        return result

    # ── Role-to-skill inference ───────────────────────────────────────

    def infer_skills_from_role(self, title: str) -> List[str]:
        """
        Return implied skills for a recognised job-title pattern.

        Only returns results for known role patterns. Returns empty list
        for unrecognised titles.
        """
        if not title:
            return []

        title_lower = title.lower().strip()

        # Direct lookup
        if title_lower in ROLE_SKILL_MAP:
            return list(ROLE_SKILL_MAP[title_lower])

        # Fuzzy: check if any key is a substring of the title
        for role, skills in ROLE_SKILL_MAP.items():
            if role in title_lower:
                return list(skills)

        return []

    # ══════════════════════════════════════════════════════════════════
    #  JOB-LEVEL PROCESSING
    # ══════════════════════════════════════════════════════════════════

    def extract_skills_from_job(self, job: Dict) -> Dict:
        """
        Full extraction pipeline for a single job dict.

        Steps
        -----
        1. If LinkedIn job with empty title → parse URL to recover title/company.
        2. Combine title + description for text-based extraction.
        3. If few skills found (≤1), apply role-based inference.
        4. Attach ``extracted_skills``, ``skill_count``, ``skill_categories``.
        """
        # Step 1 — Enrich LinkedIn jobs with URL-parsed data
        source = job.get("source", "")
        job_url = job.get("job_url", "")
        title = (job.get("title") or "").strip()
        description = (job.get("description") or "").strip()

        if (not title or title == "N/A") and "linkedin.com" in job_url:
            parsed = self.parse_linkedin_url(job_url)
            if parsed["title"]:
                job["title"] = parsed["title"]
                title = parsed["title"]
            if parsed["company"] and (not job.get("company") or job["company"] in ("", "N/A")):
                job["company"] = parsed["company"]

        # Step 2 — Text based extraction
        # Treat placeholder descriptions as empty
        effective_desc = "" if description in (
            "No description",
            "See full description on LinkedIn",
            "N/A",
            "",
        ) else description

        combined_text = f"{title} {effective_desc}"
        skills: List[str] = self.extract_skills_from_text(combined_text)

        # Step 3 — Role inference for skill-poor jobs
        if len(skills) <= 1:
            inferred = self.infer_skills_from_role(title)
            existing = set(skills)
            for s in inferred:
                if s not in existing:
                    skills.append(s)
                    existing.add(s)

        # Step 4 — Attach results
        job["extracted_skills"] = skills
        job["skill_count"] = len(skills)
        job["skill_categories"] = self._categorise_skills(skills)

        return job

    def extract_skills_from_repo(self, repo: Dict) -> Dict:
        """
        Extract skills from a GitHub repository dict.

        Uses repo description + language field.
        """
        description = (repo.get("description") or "").strip()
        language = (repo.get("language") or "").strip()
        combined = f"{language} {description}"

        skills = self.extract_skills_from_text(combined)
        repo["extracted_skills"] = skills
        repo["skill_count"] = len(skills)
        repo["skill_categories"] = self._categorise_skills(skills)

        return repo

    # ── Batch processing ──────────────────────────────────────────────

    def process_jobs_batch(self, jobs: List[Dict]) -> List[Dict]:
        """Extract skills from every job in *jobs* (in-place)."""
        logger.info(f"Processing {len(jobs)} jobs …")
        for job in jobs:
            self.extract_skills_from_job(job)
        return jobs

    def process_repos_batch(self, repos: List[Dict]) -> List[Dict]:
        """Extract skills from every repo in *repos* (in-place)."""
        logger.info(f"Processing {len(repos)} repos …")
        for repo in repos:
            self.extract_skills_from_repo(repo)
        return repos

    # ══════════════════════════════════════════════════════════════════
    #  ANALYSIS  HELPERS
    # ══════════════════════════════════════════════════════════════════

    def get_top_skills(
        self, items: List[Dict], top_n: int = 20
    ) -> List[Tuple[str, int]]:
        """Return the *top_n* most frequent skills across items."""
        counter: Counter = Counter()
        for item in items:
            counter.update(item.get("extracted_skills", []))
        return counter.most_common(top_n)

    def analyze_skills(self, items: List[Dict]) -> Dict:
        """
        Comprehensive skill analysis across a list of items (jobs or repos).
        """
        total_items = len(items)
        all_skills: List[str] = []
        for item in items:
            all_skills.extend(item.get("extracted_skills", []))

        counter = Counter(all_skills)
        unique = set(all_skills)
        top_skills = counter.most_common(30)

        # Category distribution
        category_counts: Counter = Counter()
        for skill in all_skills:
            category_counts[self.get_category(skill)] += 1

        return {
            "total_items_analyzed": total_items,
            "total_skill_mentions": len(all_skills),
            "unique_skills_found": len(unique),
            "avg_skills_per_item": round(len(all_skills) / total_items, 2) if total_items else 0,
            "top_skills": [
                {
                    "skill": s,
                    "display_name": self.get_display_name(s),
                    "count": c,
                    "percentage": round(c / total_items * 100, 1) if total_items else 0,
                    "category": self.get_category(s),
                }
                for s, c in top_skills
            ],
            "category_distribution": dict(category_counts.most_common()),
        }

    # ── Private helpers ───────────────────────────────────────────────

    def _categorise_skills(self, skills: List[str]) -> Dict[str, List[str]]:
        """Group a flat skill list by category."""
        groups: Dict[str, List[str]] = {}
        for skill in skills:
            cat = self.get_category(skill)
            groups.setdefault(cat, []).append(skill)
        return groups


# ═══════════════════════════════════════════════════════════════════════════
#  STANDALONE SELF-TEST
# ═══════════════════════════════════════════════════════════════════════════

def test_skill_extractor() -> bool:
    """Smoke-test the extractor with sample data."""
    print("\n" + "=" * 70)
    print("  SKILL EXTRACTOR — SELF-TEST")
    print("=" * 70)

    ext = SkillExtractor()

    # ── Test 1: free-text extraction ─────────────────────────────────
    print("\n[Test 1] Free-text extraction")
    sample_text = (
        "Looking for a Python developer with Django and REST API experience. "
        "Must know PostgreSQL, Docker, and AWS. Machine Learning is a plus."
    )
    skills = ext.extract_skills_from_text(sample_text)
    print(f"  Text:   {sample_text[:80]}…")
    print(f"  Skills: {skills}")
    assert "python" in skills, "Should find 'python'"
    assert "django" in skills, "Should find 'django'"
    print("  ✓ PASSED")

    # ── Test 2: LinkedIn URL parsing ─────────────────────────────────
    print("\n[Test 2] LinkedIn URL parsing")
    parsed = ext.parse_linkedin_url(
        "https://www.linkedin.com/jobs/view/data-scientist-at-netflix-4372081349"
    )
    print(f"  Parsed: {parsed}")
    assert parsed["title"] == "Data Scientist"
    assert parsed["company"] == "Netflix"
    print("  ✓ PASSED")

    # ── Test 3: role inference ───────────────────────────────────────
    print("\n[Test 3] Role inference (empty description)")
    job = {
        "title": "Data Scientist",
        "description": "No description",
        "source": "Indeed",
        "job_url": "",
    }
    ext.extract_skills_from_job(job)
    print(f"  Title:  {job['title']}")
    print(f"  Skills: {job['extracted_skills']}")
    assert len(job["extracted_skills"]) >= 3, "Role inference should add skills"
    print("  ✓ PASSED")

    # ── Test 4: LinkedIn job enrichment ──────────────────────────────
    print("\n[Test 4] LinkedIn job enrichment (empty title, URL only)")
    li_job = {
        "title": "",
        "company": "",
        "description": "See full description on LinkedIn",
        "source": "LinkedIn",
        "job_url": "https://www.linkedin.com/jobs/view/python-developer-at-google-4370749465",
    }
    ext.extract_skills_from_job(li_job)
    print(f"  Enriched title:   {li_job['title']}")
    print(f"  Enriched company: {li_job['company']}")
    print(f"  Skills:           {li_job['extracted_skills']}")
    assert li_job["title"] != "", "Title should be recovered from URL"
    assert "python" in li_job["extracted_skills"]
    print("  ✓ PASSED")

    # ── Test 5: batch + analysis ─────────────────────────────────────
    print("\n[Test 5] Batch processing & analysis")
    sample_jobs = [
        {"title": "Python Developer", "description": "Django and PostgreSQL and Docker", "source": "Indeed", "job_url": ""},
        {"title": "Data Scientist", "description": "Python, ML, TensorFlow, Pandas, SQL", "source": "Indeed", "job_url": ""},
        {"title": "Full Stack Developer", "description": "React, Node.js, MongoDB, AWS, Git", "source": "Indeed", "job_url": ""},
    ]
    ext.process_jobs_batch(sample_jobs)
    analysis = ext.analyze_skills(sample_jobs)
    print(f"  Items analysed:  {analysis['total_items_analyzed']}")
    print(f"  Skill mentions:  {analysis['total_skill_mentions']}")
    print(f"  Unique skills:   {analysis['unique_skills_found']}")
    print(f"  Top 5:")
    for entry in analysis["top_skills"][:5]:
        print(f"    • {entry['display_name']:20s}  {entry['count']}  ({entry['percentage']}%)")
    print("  ✓ PASSED")

    print("\n" + "=" * 70)
    print("  ALL TESTS PASSED ✓")
    print("=" * 70 + "\n")
    return True


if __name__ == "__main__":
    success = test_skill_extractor()
    exit(0 if success else 1)
