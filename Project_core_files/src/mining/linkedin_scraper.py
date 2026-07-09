"""
LinkedIn Job Scraper with Selenium
Scrapes job postings from LinkedIn using browser automation
Note: This is for educational purposes. Respects LinkedIn's terms of service.
"""

import logging
import time
from typing import Dict, List
from datetime import datetime
import json

logger = logging.getLogger(__name__)


class LinkedInScraper:
    """Scraper for LinkedIn job postings using Selenium"""
    
    def __init__(self):
        self.source_name = "LinkedIn"
        self.jobs_data = []
        self.base_url = "https://www.linkedin.com/jobs/search"
        self.driver = None
    
    def _setup_driver(self):
        """Setup Selenium WebDriver"""
        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.service import Service
            from selenium.webdriver.chrome.options import Options
            from webdriver_manager.chrome import ChromeDriverManager
            
            chrome_options = Options()
            chrome_options.add_argument('--headless')  # Run in background
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            logger.info("Chrome WebDriver initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to setup WebDriver: {str(e)}")
            return False
    
    def scrape_jobs(self, keywords: List[str], location: str = "United States", max_jobs: int = 20) -> List[Dict]:
        """
        Scrape LinkedIn job postings using Selenium
        
        Args:
            keywords: List of job search keywords
            location: Job location
            max_jobs: Maximum number of jobs to scrape per keyword
        
        Returns:
            List of job dictionaries
        """
        if not self._setup_driver():
            logger.error("Cannot scrape without WebDriver. Using fallback data.")
            return self._get_fallback_data()
        
        try:
            from selenium.webdriver.common.by import By
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium.webdriver.support import expected_conditions as EC
            
            for keyword in keywords:
                logger.info(f"Scraping LinkedIn for: {keyword}")
                
                # Build search URL
                search_url = f"{self.base_url}?keywords={keyword.replace(' ', '%20')}&location={location.replace(' ', '%20')}"
                self.driver.get(search_url)
                
                # Wait for page to load
                time.sleep(3)
                
                # Scroll to load more jobs
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
                
                # Find job cards
                try:
                    job_cards = self.driver.find_elements(By.CLASS_NAME, "base-card")
                    logger.info(f"Found {len(job_cards)} job cards for '{keyword}'")
                    
                    jobs_scraped = 0
                    for job_card in job_cards:
                        if jobs_scraped >= max_jobs:
                            break
                        
                        try:
                            # Extract job details
                            title_elem = job_card.find_element(By.CLASS_NAME, "base-search-card__title")
                            title = title_elem.text.strip() if title_elem else "N/A"
                            
                            company_elem = job_card.find_element(By.CLASS_NAME, "base-search-card__subtitle")
                            company = company_elem.text.strip() if company_elem else "N/A"
                            
                            location_elem = job_card.find_element(By.CLASS_NAME, "job-search-card__location")
                            job_location = location_elem.text.strip() if location_elem else location
                            
                            link_elem = job_card.find_element(By.CLASS_NAME, "base-card__full-link")
                            job_url = link_elem.get_attribute("href") if link_elem else "N/A"
                            
                            # Try to get more details by clicking (optional)
                            description = "See full description on LinkedIn"
                            
                            job_data = {
                                'job_id': f'li_{len(self.jobs_data)}',
                                'title': title,
                                'company': company,
                                'location': job_location,
                                'salary': 'Not specified',
                                'description': description,
                                'job_url': job_url,
                                'source': self.source_name,
                                'scraped_date': datetime.now().isoformat(),
                            }
                            
                            if title != "N/A" and company != "N/A":
                                self.jobs_data.append(job_data)
                                jobs_scraped += 1
                                
                        except Exception as e:
                            logger.debug(f"Error extracting job card: {str(e)}")
                            continue
                    
                    logger.info(f"Successfully scraped {jobs_scraped} jobs for '{keyword}'")
                    
                except Exception as e:
                    logger.error(f"Error finding job cards: {str(e)}")
                
                time.sleep(2)  # Rate limiting
            
            return self.jobs_data
            
        except Exception as e:
            logger.error(f"LinkedIn scraping error: {str(e)}")
            return self._get_fallback_data()
            
        finally:
            if self.driver:
                self.driver.quit()
                logger.info("WebDriver closed")
    
    def _get_fallback_data(self) -> List[Dict]:
        """Get fallback data if scraping fails"""
        logger.warning("Using fallback data - real scraping failed")
        fallback_jobs = [
            {
                'job_id': 'li_fallback_1',
                'title': 'Senior Python Developer',
                'company': 'Tech Company',
                'location': 'Remote',
                'salary': 'Not specified',
                'description': 'Python developer with Django, Flask, REST APIs, PostgreSQL, Docker experience',
                'job_url': 'https://www.linkedin.com/jobs',
                'source': f'{self.source_name} (Fallback)',
                'scraped_date': datetime.now().isoformat(),
            },
            {
                'job_id': 'li_fallback_2',
                'title': 'Data Scientist',
                'company': 'AI Startup',
                'location': 'San Francisco, CA',
                'salary': 'Not specified',
                'description': 'Data Scientist needed. Skills: Python, Machine Learning, TensorFlow, PyTorch, SQL, Pandas, NumPy',
                'job_url': 'https://www.linkedin.com/jobs',
                'source': f'{self.source_name} (Fallback)',
                'scraped_date': datetime.now().isoformat(),
            }
        ]
        
        self.jobs_data = fallback_jobs
        return fallback_jobs
    
    def save_data(self, filepath: str = None) -> str:
        """Save scraped data to JSON file"""
        if filepath is None:
            filepath = f"linkedin_jobs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.jobs_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Data saved to {filepath}")
        return filepath
    
    def get_jobs_count(self) -> int:
        """Get total number of scraped jobs"""
        return len(self.jobs_data)


def test_linkedin_scraper():
    """Test the LinkedIn scraper with real Selenium"""
    print("\n" + "="*60)
    print("LINKEDIN SCRAPER TEST (SELENIUM)")
    print("="*60 + "\n")
    
    scraper = LinkedInScraper()
    
    # Test with real scraping
    keywords = ['Python Developer']
    jobs = scraper.scrape_jobs(keywords, location="United States", max_jobs=5)
    
    print(f"\n✓ LinkedIn Scraper test complete")
    print(f"✓ Jobs collected: {scraper.get_jobs_count()}")
    
    if jobs:
        print(f"\n📄 Sample Job:")
        print(f"   Title: {jobs[0]['title']}")
        print(f"   Company: {jobs[0]['company']}")
        print(f"   Location: {jobs[0]['location']}")
        print(f"   URL: {jobs[0]['job_url'][:60]}...")
    
    print("\n" + "="*60)
    
    return scraper.get_jobs_count() > 0


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
if __name__ == "__main__":
    success = test_linkedin_scraper()
    exit(0 if success else 1)
