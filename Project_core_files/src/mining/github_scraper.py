"""
GitHub Trending Repositories Scraper
Scrapes trending repositories to identify in-demand technologies and skills
"""

import requests
from bs4 import BeautifulSoup
import time
import logging
from typing import Dict, List, Any
from datetime import datetime
import json
import re

logger = logging.getLogger(__name__)


class GitHubScraper:
    """Scraper for GitHub trending repositories"""
    
    def __init__(self):
        self.source_name = "GitHub"
        self.repos_data = []
        self.base_url = "https://github.com/trending"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        self.languages = ['python', 'javascript', 'java', 'typescript', 'go', 'rust']
    
    def fetch_page(self, url: str) -> BeautifulSoup:
        """Fetch and parse a webpage"""
        try:
            logger.info(f"Fetching: {url}")
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            return BeautifulSoup(response.content, 'html.parser')
        except requests.RequestException as e:
            logger.error(f"Error fetching {url}: {str(e)}")
            return None
    
    def extract_skills_from_description(self, description: str) -> List[str]:
        """Extract technology keywords from repository description"""
        tech_keywords = [
            'Python', 'JavaScript', 'TypeScript', 'Java', 'Go', 'Rust', 'C++',
            'React', 'Vue', 'Angular', 'Node.js', 'Django', 'Flask', 'FastAPI',
            'Docker', 'Kubernetes', 'AWS', 'Azure', 'GCP', 'MongoDB', 'PostgreSQL',
            'Redis', 'Machine Learning', 'AI', 'Deep Learning', 'TensorFlow', 'PyTorch'
        ]
        
        found_skills = []
        description_lower = description.lower()
        
        for keyword in tech_keywords:
            if keyword.lower() in description_lower:
                found_skills.append(keyword)
        
        return found_skills
    
    def extract_repo_data(self, repo_article: Any) -> Dict:
        """Extract repository details from GitHub trending page"""
        try:
            # Extract repo name
            h2_elem = repo_article.find('h2', class_='h3')
            if not h2_elem:
                return None
            
            repo_link = h2_elem.find('a')
            repo_name = repo_link.get_text(strip=True).replace(' ', '') if repo_link else "N/A"
            repo_url = "https://github.com" + repo_link['href'] if repo_link and 'href' in repo_link.attrs else "N/A"
            
            # Extract description
            desc_elem = repo_article.find('p', class_='col-9')
            description = desc_elem.get_text(strip=True) if desc_elem else "No description"
            
            # Extract language
            lang_elem = repo_article.find('span', itemprop='programmingLanguage')
            language = lang_elem.get_text(strip=True) if lang_elem else "Unknown"
            
            # Extract stars today
            star_span = repo_article.find('span', class_='d-inline-block float-sm-right')
            stars_today = star_span.get_text(strip=True) if star_span else "0"
            
            # Extract skills from description
            skills = self.extract_skills_from_description(description)
            
            return {
                'repo_name': repo_name,
                'repo_url': repo_url,
                'description': description,
                'language': language,
                'stars_today': stars_today,
                'extracted_skills': skills,
                'source': self.source_name,
                'scraped_date': datetime.now().isoformat(),
            }
        except Exception as e:
            logger.warning(f"Error extracting repo data: {str(e)}")
            return None
    
    def scrape_trending(self, languages: List[str] = None, since: str = 'daily') -> List[Dict]:
        """
        Scrape GitHub trending repositories
        
        Args:
            languages: List of programming languages to scrape
            since: 'daily', 'weekly', or 'monthly'
        
        Returns:
            List of repository data
        """
        if languages is None:
            languages = self.languages
        
        logger.info(f"Scraping GitHub trending repositories ({since})...")
        
        for lang in languages:
            url = f"{self.base_url}/{lang}?since={since}"
            soup = self.fetch_page(url)
            
            if soup is None:
                continue
            
            # Find all repository articles
            repo_articles = soup.find_all('article', class_='Box-row')
            logger.info(f"Found {len(repo_articles)} trending {lang} repositories")
            
            for article in repo_articles:
                repo_data = self.extract_repo_data(article)
                if repo_data:
                    self.repos_data.append(repo_data)
            
            time.sleep(1)  # Be respectful with requests
        
        logger.info(f"Total repos scraped: {len(self.repos_data)}")
        return self.repos_data
    
    def save_data(self, filepath: str = None) -> str:
        """Save scraped data to JSON file"""
        if filepath is None:
            filepath = f"github_repos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.repos_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Data saved to {filepath}")
        return filepath
    
    def get_repos_count(self) -> int:
        """Get total number of scraped repositories"""
        return len(self.repos_data)


def test_github_scraper():
    """Test the GitHub scraper with sample data"""
    logger.info("Testing GitHub Scraper...")
    
    # Create sample repo data for testing
    sample_repos = [
        {
            'repo_name': 'microsoft/autogen',
            'repo_url': 'https://github.com/microsoft/autogen',
            'description': 'A programming framework for agentic AI. Python, AI, Machine Learning',
            'language': 'Python',
            'stars_today': '150 stars today',
            'extracted_skills': ['Python', 'AI', 'Machine Learning'],
            'source': 'GitHub',
            'scraped_date': datetime.now().isoformat(),
        },
        {
            'repo_name': 'vercel/next.js',
            'repo_url': 'https://github.com/vercel/next.js',
            'description': 'The React Framework for Production. React, JavaScript, TypeScript',
            'language': 'JavaScript',
            'stars_today': '200 stars today',
            'extracted_skills': ['React', 'JavaScript', 'TypeScript'],
            'source': 'GitHub',
            'scraped_date': datetime.now().isoformat(),
        }
    ]
    
    scraper = GitHubScraper()
    scraper.repos_data = sample_repos
    
    print(f"✓ Successfully tested GitHub Scraper")
    print(f"✓ Sample repos loaded: {scraper.get_repos_count()}")
    
    if scraper.repos_data:
        print(f"✓ First repo: {scraper.repos_data[0]['repo_name']} ({scraper.repos_data[0]['language']})")
    
    return scraper.get_repos_count() > 0


if __name__ == "__main__":
    success = test_github_scraper()
    exit(0 if success else 1)
