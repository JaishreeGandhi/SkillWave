"""
Mining Orchestrator
Coordinates all scraping activities and manages data collection
"""

import logging
import json
from datetime import datetime
from typing import List, Dict
from pathlib import Path

from indeed_scraper import IndeedScraper
from github_scraper import GitHubScraper
from linkedin_scraper import LinkedInScraper

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class MiningOrchestrator:
    """Orchestrates all mining/scraping operations"""
    
    def __init__(self, data_dir: str = None):
        if data_dir is None:
            self.data_dir = Path(__file__).parent.parent.parent / "data"
        else:
            self.data_dir = Path(data_dir).resolve()
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        self.indeed_scraper = IndeedScraper()
        self.github_scraper = GitHubScraper()
        self.linkedin_scraper = LinkedInScraper()
        
        self.all_jobs = []
        self.all_repos = []
    
    def mine_indeed_jobs(self, keywords: List[str], location: str = "", max_jobs: int = 20) -> List[Dict]:
        """Mine job postings from Indeed using Selenium"""
        logger.info(f"Mining Indeed jobs for keywords: {keywords}")
        
        jobs = self.indeed_scraper.scrape_multiple_keywords(keywords, location, max_jobs)
        self.all_jobs.extend(jobs)
        
        logger.info(f"Mined {len(jobs)} jobs from Indeed")
        return jobs
    
    def mine_github_repos(self, languages: List[str] = None, since: str = 'daily') -> List[Dict]:
        """Mine trending repositories from GitHub"""
        logger.info(f"Mining GitHub trending repos...")
        
        repos = self.github_scraper.scrape_trending(languages, since)
        self.all_repos.extend(repos)
        
        logger.info(f"Mined {len(repos)} repos from GitHub")
        return repos
    
    def mine_linkedin_jobs(self, keywords: List[str], location: str = "United States", max_jobs: int = 20) -> List[Dict]:
        """Mine job postings from LinkedIn using Selenium"""
        logger.info(f"Mining LinkedIn jobs...")
        
        jobs = self.linkedin_scraper.scrape_jobs(keywords, location, max_jobs)
        self.all_jobs.extend(jobs)
        
        logger.info(f"Mined {len(jobs)} jobs from LinkedIn")
        return jobs
    
    def mine_all(self, job_keywords: List[str] = None, github_langs: List[str] = None, max_jobs_per_source: int = 10) -> Dict:
        """Run all miners and collect data"""
        if job_keywords is None:
            job_keywords = ['Python', 'Java', 'Software Engineer']  # Broader keywords for better results
        
        if github_langs is None:
            github_langs = ['python', 'javascript']
        
        logger.info("="*60)
        logger.info("STARTING FULL MINING OPERATION")
        logger.info("="*60)
        
        # Mine Indeed with Selenium - no location restriction for global results
        indeed_jobs = self.mine_indeed_jobs(job_keywords, location="", max_jobs=max_jobs_per_source)
        
        # Mine GitHub
        github_repos = self.mine_github_repos(github_langs, since='weekly')
        
        # Mine LinkedIn with Selenium
        linkedin_jobs = self.mine_linkedin_jobs(job_keywords, max_jobs=max_jobs_per_source)
        
        results = {
            'indeed_jobs': indeed_jobs,
            'github_repos': github_repos,
            'linkedin_jobs': linkedin_jobs,
            'total_jobs': len(self.all_jobs),
            'total_repos': len(self.all_repos),
            'mining_date': datetime.now().isoformat()
        }
        
        logger.info("="*60)
        logger.info(f"MINING COMPLETE - Total Jobs: {results['total_jobs']}, Total Repos: {results['total_repos']}")
        logger.info("="*60)
        
        return results
    
    def save_all_data(self, filename: str = None):
        """Save all collected data to JSON file"""
        if filename is None:
            filename = f"mining_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        filepath = self.data_dir / filename
        
        data = {
            'jobs': self.all_jobs,
            'repos': self.all_repos,
            'stats': {
                'total_jobs': len(self.all_jobs),
                'total_repos': len(self.all_repos),
                'jobs_by_source': self._count_by_source(self.all_jobs),
                'repos_by_language': self._count_repos_by_language(self.all_repos)
            },
            'mining_date': datetime.now().isoformat()
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"All data saved to {filepath}")
        return str(filepath)
    
    def _count_by_source(self, jobs: List[Dict]) -> Dict:
        """Count jobs by source"""
        sources = {}
        for job in jobs:
            source = job.get('source', 'Unknown')
            sources[source] = sources.get(source, 0) + 1
        return sources
    
    def _count_repos_by_language(self, repos: List[Dict]) -> Dict:
        """Count repos by language"""
        languages = {}
        for repo in repos:
            lang = repo.get('language', 'Unknown')
            languages[lang] = languages.get(lang, 0) + 1
        return languages
    
    def get_statistics(self) -> Dict:
        """Get mining statistics"""
        return {
            'total_jobs_collected': len(self.all_jobs),
            'total_repos_collected': len(self.all_repos),
            'jobs_by_source': self._count_by_source(self.all_jobs),
            'repos_by_language': self._count_repos_by_language(self.all_repos),
        }


def demo_mining():
    """Demonstration of mining orchestrator with real Selenium scraping"""
    print("\n" + "="*60)
    print("MINING ORCHESTRATOR DEMO - REAL DATA COLLECTION")
    print("="*60 + "\n")
    
    orchestrator = MiningOrchestrator()
    
    # Run all miners with real scraping
    print("⏳ Starting mining... This will take 2-3 minutes")
    print("   - LinkedIn (Selenium)")
    print("   - Indeed (Selenium)")
    print("   - GitHub (Live API)\n")
    
    results = orchestrator.mine_all(
        job_keywords=['Python', 'Software Engineer', 'Data Scientist'],
        github_langs=['python', 'javascript'],
        max_jobs_per_source=20  # Collect more data
    )
    
    # Save data
    filepath = orchestrator.save_all_data()
    
    # Show statistics
    stats = orchestrator.get_statistics()
    
    print("\n" + "="*60)
    print("MINING STATISTICS")
    print("="*60)
    print(f"Total Jobs: {stats['total_jobs_collected']}")
    print(f"Total Repos: {stats['total_repos_collected']}")
    print(f"\nJobs by Source: {stats['jobs_by_source']}")
    print(f"Repos by Language: {stats['repos_by_language']}")
    print("="*60 + "\n")
    
    print(f"✓ Data saved to: {filepath}")
    print("\n✓ Mining orchestrator working successfully!")
    
    return True


if __name__ == "__main__":
    success = demo_mining()
    exit(0 if success else 1)
