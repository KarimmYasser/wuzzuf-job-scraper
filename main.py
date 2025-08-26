from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import pandas as pd
import time
import json
import re
import logging
from datetime import datetime

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class WuzzufJobScraper:
    def __init__(self, headless=True):
        """Initialize the scraper with Chrome driver"""
        self.jobs_data = []
        self.headless = headless
        self.driver = None
        self.base_url = "https://wuzzuf.net"
        
        # Engineering keywords for filtering
        self.engineering_keywords = [
            'software', 'mechanical', 'civil', 'electrical', 'computer', 
            'chemical', 'industrial', 'aerospace', 'biomedical', 'environmental',
            'developer', 'programmer', 'engineer', 'architect', 'analyst', 'devops',
            'data', 'machine learning', 'ai', 'python', 'java', 'react', 'node'
        ]
        
        self.setup_driver()
    
    def setup_driver(self):
        """Set up Chrome driver with appropriate options"""
        try:
            chrome_options = Options()
            
            if self.headless:
                chrome_options.add_argument('--headless')
            
            # Stealth options to avoid detection
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
            
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            logger.info("Chrome driver initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Chrome driver: {str(e)}")
            raise
    
    def is_engineering_job(self, title, description=""):
        """Check if a job is related to engineering"""
        text = f"{title} {description}".lower()
        return any(keyword in text for keyword in self.engineering_keywords)
    
    def clean_text(self, text):
        """Clean up text data"""
        if not text:
            return ""
        cleaned = re.sub(r'\s+', ' ', text.strip())
        return cleaned
    
    def wait_for_page_load(self, timeout=15):
        """Wait for page to load completely"""
        try:
            # Wait for the loading spinner to disappear if it exists
            WebDriverWait(self.driver, 3).until(
                EC.invisibility_of_element_located((By.CLASS_NAME, "entry-loader"))
            )
        except TimeoutException:
            pass  # Spinner might not exist
        
        # Wait a bit more for React to render
        time.sleep(3)
        return True
    
    def load_search_page(self, search_term="mechanical engineer", page_number=0):
        """Load Wuzzuf search page with the correct URL format using the 'start' attribute."""
        try:
            formatted_term = search_term.replace(" ", "%20")
            search_url = f"{self.base_url}/search/jobs/?q={formatted_term}&a=navbl&start={page_number}"
            
            logger.info(f"Loading search page: {search_url}")
            self.driver.get(search_url)
            self.wait_for_page_load()
            
            current_url = self.driver.current_url
            logger.info(f"Current URL: {current_url}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error loading search page: {str(e)}")
            return False

    def scrape_jobs(self, search_terms=["mechanical engineer"], max_pages=3):
        """Main scraping function, modified to use URL pagination."""
        logger.info("🚀 Starting Wuzzuf job scraping...")
        
        try:
            for term in search_terms:
                logger.info(f"\n--- Searching for: {term} ---")
                
                # Scrape multiple pages for this search term
                for page in range(0, max_pages):
                    logger.info(f"📄 Scraping page {page + 1} for '{term}'...")
                    
                    if not self.load_search_page(term, page_number=page):
                        logger.warning(f"Failed to load page {page + 1} for {term}")
                        continue
                    
                    page_jobs = self.scrape_current_page()
                    self.jobs_data.extend(page_jobs)
                    
                    logger.info(f"Page {page + 1}: {len(page_jobs)} engineering jobs found")
                    logger.info(f"Total jobs collected: {len(self.jobs_data)}")
                    
                    # No need for a try_next_page method here, just a small delay
                    time.sleep(3)
                
                time.sleep(5)
            
            logger.info(f"✅ Scraping completed! Total engineering jobs: {len(self.jobs_data)}")
            return self.jobs_data
            
        except Exception as e:
            logger.error(f"Error during scraping: {str(e)}")
            return self.jobs_data
        
        finally:
            if self.driver:
                self.driver.quit()
                logger.info("Browser closed")
    
    def extract_job_from_element(self, job_element):
        """Extract job information from a job card element"""
        try:
            job_data = {}
            
            # Get all text from the job card first
            card_text = job_element.text
            if not card_text.strip():
                return None
            
            # Try different approaches to find job title
            title = None
            
            # Method 1: Look for h2, h3, or strong tags
            title_selectors = ["h2", "h3", "strong", "h4", "h1"]
            for selector in title_selectors:
                try:
                    title_elem = job_element.find_element(By.TAG_NAME, selector)
                    title = self.clean_text(title_elem.text)
                    if title and len(title) > 5:  # Make sure it's substantial
                        break
                except NoSuchElementException:
                    continue
            
            # Method 2: Look for clickable links (job titles are usually links)
            if not title:
                try:
                    link_elems = job_element.find_elements(By.TAG_NAME, "a")
                    for link in link_elems:
                        href = link.get_attribute("href")
                        if href and "/jobs/" in href:
                            potential_title = self.clean_text(link.text)
                            if potential_title and len(potential_title) > 5:
                                title = potential_title
                                job_data['application_link'] = href
                                break
                except NoSuchElementException:
                    pass
            
            # Method 3: Use the first meaningful line of text
            if not title:
                lines = card_text.split('\n')
                for line in lines:
                    clean_line = self.clean_text(line)
                    if len(clean_line) > 10 and not any(skip in clean_line.lower() for skip in ['posted', 'days ago', 'hours ago', 'location']):
                        title = clean_line
                        break
            
            if not title:
                logger.warning("Could not extract job title from element")
                return None
            
            job_data['title'] = title
            
            # Extract company name - usually appears after job title
            company = "Not specified"
            lines = card_text.split('\n')
            for i, line in enumerate(lines):
                if title in line and i + 1 < len(lines):
                    potential_company = self.clean_text(lines[i + 1])
                    if potential_company and len(potential_company) > 2:
                        company = potential_company
                        break
            
            job_data['company'] = company
            
            # Extract location - look for common Egyptian cities or "Remote"
            location = "Not specified"
            location_keywords = ['cairo', 'alexandria', 'giza', 'remote', 'egypt', 'شركة', 'maadi', '6th october', 'new capital']
            for line in lines:
                line_lower = line.lower()
                if any(loc in line_lower for loc in location_keywords):
                    location = self.clean_text(line)
                    break
            
            job_data['location'] = location
            
            # Extract posting date
            posting_date = "Not specified"
            date_patterns = [r'\d+\s*(day|week|month|hour)s?\s*ago', r'posted\s*\d+', r'\d+[dhm]']
            for pattern in date_patterns:
                match = re.search(pattern, card_text.lower())
                if match:
                    posting_date = match.group()
                    break
            
            job_data['posting_date'] = posting_date
            
            # Extract experience level
            exp_level = "Not specified"
            text_lower = card_text.lower()
            if any(word in text_lower for word in ['fresh', 'entry', 'junior', '0-1', '0-2', 'graduate']):
                exp_level = "Entry Level"
            elif any(word in text_lower for word in ['senior', '5+', '7+', 'lead', 'principal', 'manager']):
                exp_level = "Senior Level"
            elif any(word in text_lower for word in ['mid', 'intermediate', '2-5', '3-5', '2-4']):
                exp_level = "Mid Level"
            
            job_data['experience_level'] = exp_level
            
            # Store full description (limited to 500 chars)
            job_data['description'] = self.clean_text(card_text)[:500]
            
            # Default values
            job_data.setdefault('application_link', 'Not found')
            job_data['job_type'] = 'Not specified'
            job_data['skills'] = 'Not specified'
            job_data['scraped_at'] = datetime.now().isoformat()
            
            return job_data
            
        except Exception as e:
            logger.warning(f"Error extracting job data: {str(e)}")
            return None
    
    def find_job_elements(self):
        """Try different strategies to find job listing elements"""
        job_elements = []
        
        # Strategy 1: Look for common job card patterns
        selectors = [
            # Common class-based selectors
            "[class*='job-card']",
            "[class*='JobCard']", 
            "[class*='job-listing']",
            "[class*='job-item']",
            "[class*='listing']",
            # ID-based selectors
            "[id*='job']",
            # Data attribute selectors
            "[data-testid*='job']",
            "[data-cy*='job']",
            # Generic container selectors that might hold job info
            "article",
            ".card",
            "[class*='card']",
            # Last resort - look for divs with substantial content
            "div"
        ]
        
        for selector in selectors:
            try:
                elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                
                # Filter elements that actually contain job-like content
                potential_jobs = []
                for elem in elements:
                    text = elem.text.strip()
                    # Check if this element likely contains a job listing
                    if (len(text) > 50 and  # Has substantial content
                        any(keyword in text.lower() for keyword in ['engineer', 'developer', 'job', 'company', 'experience']) and
                        not any(skip in text.lower() for skip in ['footer', 'header', 'navigation', 'menu'])):
                        potential_jobs.append(elem)
                
                if potential_jobs:
                    logger.info(f"Found {len(potential_jobs)} potential job elements using selector: {selector}")
                    return potential_jobs
                    
            except Exception as e:
                continue
        
        logger.warning("Could not find job elements with any selector")
        return []
    
    def scrape_current_page(self):
        """Scrape jobs from the currently loaded page"""
        try:
            logger.info("Scraping current page...")
            
            # Give the page time to fully load
            time.sleep(5)
            
            # Debug: Print current page info
            logger.info(f"Current URL: {self.driver.current_url}")
            logger.info(f"Page title: {self.driver.title}")
            
            # Find job elements
            job_elements = self.find_job_elements()
            
            if not job_elements:
                logger.warning("No job elements found on this page")
                # Debug: Save page source to file for inspection
                with open("page_debug.html", "w", encoding="utf-8") as f:
                    f.write(self.driver.page_source)
                logger.info("Saved page source to page_debug.html for manual inspection")
                return []
            
            page_jobs = []
            for i, element in enumerate(job_elements[:50]):  # Limit to first 20 elements
                try:
                    job_data = self.extract_job_from_element(element)
                    if job_data and self.is_engineering_job(job_data['title'], job_data.get('description', '')):
                        page_jobs.append(job_data)
                        logger.info(f"✅ Job {len(page_jobs)}: {job_data['title']} at {job_data['company']}")
                    elif job_data:
                        logger.debug(f"Skipped non-engineering job: {job_data['title']}")
                    
                except Exception as e:
                    logger.warning(f"Error processing job element {i+1}: {str(e)}")
                    continue
            
            logger.info(f"Found {len(page_jobs)} engineering jobs on this page")
            return page_jobs
            
        except Exception as e:
            logger.error(f"Error scraping current page: {str(e)}")
            return []

    def save_data(self, filename_prefix="wuzzuf_engineering_jobs"):
        """Save scraped data to CSV and JSON"""
        if not self.jobs_data:
            logger.warning("No data to save!")
            print("❌ No jobs were found. Check the debug file 'page_debug.html' to see what the page actually contains.")
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Create DataFrame
        df = pd.DataFrame(self.jobs_data)
        
        # Save as CSV
        csv_filename = f"{filename_prefix}_{len(self.jobs_data)}_jobs_{timestamp}.csv"
        df.to_csv(csv_filename, index=False, encoding='utf-8')
        logger.info(f"Data saved to {csv_filename}")
        
        # Save as JSON
        json_filename = f"{filename_prefix}_{len(self.jobs_data)}_jobs_{timestamp}.json"
        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump(self.jobs_data, f, indent=2, ensure_ascii=False)
        logger.info(f"Data saved to {json_filename}")
        
        # Print summary statistics
        print("\n🎉 SCRAPING RESULTS 🎉")
        print(f"Total engineering jobs found: {len(self.jobs_data)}")
        if len(self.jobs_data) > 0:
            print(f"\n📊 Top companies:")
            print(df['company'].value_counts().head())
            print(f"\n🏠 Top locations:")
            print(df['location'].value_counts().head())
            print(f"\n💼 Experience levels:")
            print(df['experience_level'].value_counts())

def main():
    """Main function to run the scraper"""
    print("🚀 Starting Updated Wuzzuf Engineering Jobs Scraper!")
    print("Now using the correct URL format based on your example! 🎯\n")
    
    # Ask user preferences
    show_browser = input("Do you want to see the browser while scraping? (y/n): ").lower().startswith('y')
    
    # Get search terms from user
    print("\nDefault search terms: mechanical engineer, software engineer, civil engineer")
    custom_terms = input("Enter your own search terms (comma-separated) or press Enter for default: ").strip()
    
    if custom_terms:
        search_terms = [term.strip() for term in custom_terms.split(',')]
    else:
        search_terms = ["mechanical engineer", "software engineer", "civil engineer"]
    
    max_pages = 10  # Keep it small while testing
    
    try:
        scraper = WuzzufJobScraper(headless=not show_browser)
        
        # Start scraping
        scraper.scrape_jobs(search_terms=search_terms, max_pages=max_pages)
        
        # Save results
        scraper.save_data()
        
        print("\n✅ Scraping completed! Check your files for results.")
        if len(scraper.jobs_data) == 0:
            print("🔍 If no jobs were found, check the 'page_debug.html' file to see the actual page structure.")
        
    except KeyboardInterrupt:
        scraper.save_data()
        print("\n⏹️ Scraping interrupted by user")
    except Exception as e:
        print(f"\n❌ An error occurred: {str(e)}")
        logger.error(f"Main execution error: {str(e)}")

if __name__ == "__main__":
    main()