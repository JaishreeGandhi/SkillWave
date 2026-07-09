# Mining Module - Web scraping and data collection
from .scraper import JobScraper
from .indeed_scraper import IndeedScraper
from .linkedin_scraper import LinkedInScraper
from .github_scraper import GitHubScraper

__all__ = ['JobScraper', 'IndeedScraper', 'LinkedInScraper', 'GitHubScraper']
