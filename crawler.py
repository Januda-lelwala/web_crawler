"""
Tor-Compatible Web Crawler
WARNING: Use responsibly and legally. Only crawl sites you have permission to access.
"""

import requests
import time
import re
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from collections import deque
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('crawler.log'),
        logging.StreamHandler()
    ]
)

class TorWebCrawler:
    def __init__(self, start_url, max_pages=50, delay=2):
        """
        Initialize the Tor web crawler.
        
        Args:
            start_url: The starting .onion URL to crawl
            max_pages: Maximum number of pages to crawl
            delay: Delay between requests (seconds) to avoid overwhelming servers
        """
        self.start_url = start_url
        self.max_pages = max_pages
        self.delay = delay
        self.visited_urls = set()
        self.urls_to_visit = deque([start_url])
        self.crawled_data = []
        
        # Tor proxy configuration (default Tor SOCKS proxy)
        self.session = requests.Session()
        self.session.proxies = {
            'http': 'socks5h://127.0.0.1:9050',
            'https': 'socks5h://127.0.0.1:9050'
        }
        
        # User agent to identify the crawler
        self.session.headers.update({
            'User-Agent': 'TorWebCrawler/1.0 (Educational Purpose)'
        })
        
    def is_valid_url(self, url):
        """Check if URL is valid and belongs to the same domain."""
        parsed = urlparse(url)
        return bool(parsed.netloc) and bool(parsed.scheme)
    
    def get_page_content(self, url):
        """
        Fetch page content through Tor network.
        
        Args:
            url: The URL to fetch
            
        Returns:
            BeautifulSoup object or None if request fails
        """
        try:
            logging.info(f"Fetching: {url}")
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            if 'text/html' in response.headers.get('Content-Type', ''):
                return BeautifulSoup(response.text, 'html.parser')
            else:
                logging.warning(f"Non-HTML content at {url}")
                return None
                
        except requests.exceptions.RequestException as e:
            logging.error(f"Error fetching {url}: {str(e)}")
            return None
    
    def extract_links(self, soup, base_url):
        """
        Extract all links from the page.
        
        Args:
            soup: BeautifulSoup object
            base_url: Base URL for resolving relative links
            
        Returns:
            Set of URLs found on the page
        """
        links = set()
        
        if soup is None:
            return links
        
        for link in soup.find_all('a', href=True):
            href = link['href']
            full_url = urljoin(base_url, href)
            
            # Only add .onion links for dark web crawling
            if '.onion' in full_url and self.is_valid_url(full_url):
                links.add(full_url)
        
        return links
    
    def extract_data(self, soup, url):
        """
        Extract relevant data from the page.
        
        Args:
            soup: BeautifulSoup object
            url: Current URL
            
        Returns:
            Dictionary containing extracted data
        """
        if soup is None:
            return None
        
        data = {
            'url': url,
            'title': '',
            'text_content': '',
            'links_count': 0,
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
        }
        
        # Extract title
        title_tag = soup.find('title')
        if title_tag:
            data['title'] = title_tag.get_text().strip()
        
        # Extract main text content
        paragraphs = soup.find_all('p')
        data['text_content'] = ' '.join([p.get_text().strip() for p in paragraphs[:5]])  # First 5 paragraphs
        
        # Count links
        data['links_count'] = len(soup.find_all('a'))
        
        return data
    
    def crawl(self):
        """
        Main crawling function.
        """
        logging.info("Starting crawler...")
        logging.info(f"Target: {self.start_url}")
        logging.info(f"Max pages: {self.max_pages}")
        
        pages_crawled = 0
        
        while self.urls_to_visit and pages_crawled < self.max_pages:
            current_url = self.urls_to_visit.popleft()
            
            # Skip if already visited
            if current_url in self.visited_urls:
                continue
            
            # Mark as visited
            self.visited_urls.add(current_url)
            
            # Fetch page content
            soup = self.get_page_content(current_url)
            
            if soup:
                # Extract data
                page_data = self.extract_data(soup, current_url)
                if page_data:
                    self.crawled_data.append(page_data)
                    logging.info(f"Crawled: {page_data['title'][:50]}")
                
                # Extract and queue new links
                links = self.extract_links(soup, current_url)
                for link in links:
                    if link not in self.visited_urls:
                        self.urls_to_visit.append(link)
                
                pages_crawled += 1
                logging.info(f"Progress: {pages_crawled}/{self.max_pages} pages")
            
            # Respectful delay between requests
            time.sleep(self.delay)
        
        logging.info(f"Crawling completed. Total pages crawled: {pages_crawled}")
        return self.crawled_data
    
    def save_results(self, filename='crawl_results.txt'):
        """
        Save crawled data to a file.
        
        Args:
            filename: Output filename
        """
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(f"Web Crawl Results\n")
                f.write(f"Start URL: {self.start_url}\n")
                f.write(f"Total Pages Crawled: {len(self.crawled_data)}\n")
                f.write(f"{'='*80}\n\n")
                
                for idx, data in enumerate(self.crawled_data, 1):
                    f.write(f"Page {idx}\n")
                    f.write(f"URL: {data['url']}\n")
                    f.write(f"Title: {data['title']}\n")
                    f.write(f"Links: {data['links_count']}\n")
                    f.write(f"Timestamp: {data['timestamp']}\n")
                    f.write(f"Content Preview: {data['text_content'][:200]}...\n")
                    f.write(f"{'-'*80}\n\n")
            
            logging.info(f"Results saved to {filename}")
        except Exception as e:
            logging.error(f"Error saving results: {str(e)}")


def main():
    """
    Example usage of the Tor web crawler.
    """
    print("="*80)
    print("TOR WEB CRAWLER")
    print("WARNING: Use responsibly and legally!")
    print("="*80)
    print()
    
    # Example configuration
    # Replace with an actual .onion URL you have permission to crawl
    START_URL = input("Enter .onion URL to crawl: ").strip()
    
    if not START_URL:
        print("Error: No URL provided")
        return
    
    if '.onion' not in START_URL:
        print("Warning: This appears to be a clearnet URL, not a .onion address")
        proceed = input("Continue anyway? (yes/no): ").strip().lower()
        if proceed != 'yes':
            return
    
    MAX_PAGES = int(input("Maximum pages to crawl (default 50): ") or 50)
    DELAY = float(input("Delay between requests in seconds (default 2): ") or 2)
    
    # Initialize crawler
    crawler = TorWebCrawler(
        start_url=START_URL,
        max_pages=MAX_PAGES,
        delay=DELAY
    )
    
    # Start crawling
    try:
        results = crawler.crawl()
        
        # Save results
        crawler.save_results()
        
        print(f"\nCrawling complete! Crawled {len(results)} pages.")
        print("Results saved to crawl_results.txt")
        
    except KeyboardInterrupt:
        print("\nCrawling interrupted by user")
        crawler.save_results('crawl_results_partial.txt')
    except Exception as e:
        logging.error(f"Unexpected error: {str(e)}")


if __name__ == "__main__":
    main()
