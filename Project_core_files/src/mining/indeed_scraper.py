"""
Indeed.com Job Scraper with Selenium
Scrapes job postings using browser automation to bypass 403 errors
"""

import time
import logging
from typing import Dict, List
from datetime import datetime
import json
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


class IndeedScraper:
    """Scraper for Indeed.com job postings with Selenium"""
    
    def __init__(self):
        self.source_name = "Indeed"
        self.jobs_data = []
        self.base_url = "https://www.indeed.com/jobs"
        self.driver = None
    
    def _setup_driver(self):
        """Setup Selenium WebDriver"""
        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.service import Service
            from selenium.webdriver.chrome.options import Options
            from webdriver_manager.chrome import ChromeDriverManager
            
            chrome_options = Options()
            chrome_options.add_argument('--headless')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            logger.info("Chrome WebDriver initialized for Indeed")
            return True
            
        except Exception as e:
            logger.error(f"Failed to setup WebDriver: {str(e)}")
            return False
    
    def extract_job_data(self, job_card) -> Dict:
        """Extract job details from Indeed job card"""
        try:
            # Extract job title
            title_elem = job_card.find('h2', class_='jobTitle')
            if not title_elem:
                title_elem = job_card.find('a', class_='jcs-JobTitle')
            title = title_elem.get_text(strip=True) if title_elem else "N/A"
            
            # Extract company name
            company_elem = job_card.find('span', class_='companyName')
            company = company_elem.get_text(strip=True) if company_elem else "N/A"
            
            # Extract location
            location_elem = job_card.find('div', class_='companyLocation')
            location = location_elem.get_text(strip=True) if location_elem else "N/A"
            
            # Extract salary
            salary_elem = job_card.find('span', class_='salary-snippet')
            if not salary_elem:
                salary_elem = job_card.find('div', class_='salary-snippet-container')
            salary = salary_elem.get_text(strip=True) if salary_elem else "Not specified"
            
            # Extract job description snippet
            desc_elem = job_card.find('div', class_='job-snippet')
            if not desc_elem:
                desc_elem = job_card.find('ul', class_='jobCardShelfContainer')
            description = desc_elem.get_text(strip=True) if desc_elem else "No description"
            
            # Extract job URL
            link_elem = job_card.find('a', class_='jcs-JobTitle')
            if not link_elem:
                link_elem = job_card.find('a')
            job_url = "https://www.indeed.com" + link_elem['href'] if link_elem and 'href' in link_elem.attrs else "N/A"
            
            # Extract job ID
            job_id = job_card.get('data-jk', f'indeed_{len(self.jobs_data)}')
            
            return {
                'job_id': job_id,
                'title': title,
                'company': company,
                'location': location,
                'salary': salary,
                'description': description,
                'job_url': job_url,
                'source': self.source_name,
                'scraped_date': datetime.now().isoformat(),
            }
        except Exception as e:
            logger.debug(f"Error extracting job data: {str(e)}")
            return None
    
    def scrape_with_selenium(self, keyword: str, location: str = "", max_jobs: int = 20) -> List[Dict]:
        """Scrape Indeed using Selenium to bypass 403 errors"""
        if not self._setup_driver():
            logger.error("Cannot scrape without WebDriver")
            return []
        
        try:
            logger.info(f"Scraping Indeed for: {keyword}" + (f" in {location}" if location else ""))
            
            # Build search URL - no location restriction if empty
            search_url = f"{self.base_url}?q={keyword.replace(' ', '+')}"
            if location:
                search_url += f"&l={location}"
            self.driver.get(search_url)
            
            # Wait for page to load
            time.sleep(5)
            
            # Scroll to load more jobs
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(3)
            
            # Get page source and parse with BeautifulSoup
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # Try multiple selectors for job cards
            job_cards = soup.find_all('div', class_='job_seen_beacon')
            
            if not job_cards:
                job_cards = soup.find_all('div', {'data-jk': True})
            
            if not job_cards:
                job_cards = soup.find_all('div', class_='slider_item')
            
            if not job_cards:
                job_cards = soup.find_all('td', class_='resultContent')
            
            if not job_cards:
                # Try finding any div with job-related attributes
                job_cards = soup.find_all('div', class_=lambda x: x and 'cardOutline' in x)
            
            logger.info(f"Found {len(job_cards)} job cards for '{keyword}'")
            
            jobs_scraped = 0
            for job_card in job_cards:
                if jobs_scraped >= max_jobs:
                    break
                
                job_data = self.extract_job_data(job_card)
                if job_data and job_data.get('title') != "N/A":
                    self.jobs_data.append(job_data)
                    jobs_scraped += 1
            
            logger.info(f"Successfully scraped {jobs_scraped} jobs from Indeed")
            return self.jobs_data
            
        except Exception as e:
            logger.error(f"Indeed scraping error: {str(e)}")
            return []
            
        finally:
            if self.driver:
                self.driver.quit()
                logger.info("WebDriver closed")
    
    def scrape_multiple_keywords(self, keywords: List[str], location: str = "", max_jobs: int = 20) -> List[Dict]:
        """Scrape jobs for multiple keywords using Selenium"""
        for keyword in keywords:
            self.scrape_with_selenium(keyword, location, max_jobs)
            time.sleep(2)  # Rate limiting between keywords
        
        return self.jobs_data
    
    def save_data(self, filepath: str = None) -> str:
        """Save scraped data to JSON file"""
        if filepath is None:
            filepath = f"indeed_jobs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.jobs_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Data saved to {filepath}")
        return filepath
    
    def get_jobs_count(self) -> int:
        """Get total number of scraped jobs"""
        return len(self.jobs_data)


def test_indeed_scraper():
    """Test the Indeed scraper with Selenium"""
    print("\n" + "="*60)
    print("INDEED SCRAPER TEST (SELENIUM)")
    print("="*60 + "\n")
    
    scraper = IndeedScraper()
    
    # Test with real Selenium scraping - no location restriction for better results
    keywords = ['Python Developer']
    jobs = scraper.scrape_multiple_keywords(keywords, location="", max_jobs=5)
    
    print(f"\n✓ Indeed Scraper test complete")
    print(f"✓ Jobs collected: {scraper.get_jobs_count()}")
    
    if jobs:
        print(f"\n📄 Sample Job:")
        print(f"   Title: {jobs[0]['title']}")
        print(f"   Company: {jobs[0]['company']}")
        print(f"   Location: {jobs[0]['location']}")
        print(f"   Salary: {jobs[0]['salary']}")
    
    print("\n" + "="*60)
    
    return scraper.get_jobs_count() > 0


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    success = test_indeed_scraper()
    exit(0 if success else 1)
