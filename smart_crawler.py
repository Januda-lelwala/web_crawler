"""
Smart Keyword-Based Crawler with BERT
Uses BERT embeddings to intelligently find the most relevant links for a given keyword.
"""

import requests
import time
import torch
import numpy as np
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from transformers import BertTokenizer, BertModel
from sklearn.metrics.pairwise import cosine_similarity
import logging
from typing import List, Tuple, Dict
import warnings

warnings.filterwarnings('ignore')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('smart_crawler.log'),
        logging.StreamHandler()
    ]
)


class BERTSmartCrawler:
    def __init__(self, keyword: str, start_url: str, max_depth: int = 5, 
                 use_tor: bool = True, delay: float = 2.0):
        """
        Initialize the BERT-powered smart crawler.
        
        Args:
            keyword: The keyword to search for
            start_url: Starting URL (.onion or clearnet)
            max_depth: Maximum depth of crawling
            use_tor: Whether to use Tor proxy
            delay: Delay between requests in seconds
        """
        self.keyword = keyword
        self.start_url = start_url
        self.max_depth = max_depth
        self.delay = delay
        self.visited_urls = set()
        self.found_links = []
        
        # Initialize session
        self.session = requests.Session()
        if use_tor:
            self.session.proxies = {
                'http': 'socks5h://127.0.0.1:9050',
                'https': 'socks5h://127.0.0.1:9050'
            }
        
        self.session.headers.update({
            'User-Agent': 'SmartCrawler/1.0 (BERT-Powered)'
        })
        
        # Initialize BERT model
        logging.info("Loading BERT model...")
        self.tokenizer = BertTokenizer.from_pretrained('bert-base-uncased')
        self.model = BertModel.from_pretrained('bert-base-uncased')
        self.model.eval()
        
        # Get keyword embedding
        self.keyword_embedding = self._get_embedding(keyword)
        logging.info("BERT model loaded successfully")
    
    def _get_embedding(self, text: str) -> np.ndarray:
        """
        Get BERT embedding for a given text.
        
        Args:
            text: Input text
            
        Returns:
            Numpy array of the embedding
        """
        # Tokenize and encode
        inputs = self.tokenizer(
            text, 
            return_tensors='pt', 
            truncation=True, 
            max_length=512,
            padding=True
        )
        
        # Get embeddings
        with torch.no_grad():
            outputs = self.model(**inputs)
            # Use [CLS] token embedding (first token)
            embedding = outputs.last_hidden_state[:, 0, :].numpy()
        
        return embedding
    
    def _calculate_similarity(self, text: str) -> float:
        """
        Calculate cosine similarity between keyword and text.
        
        Args:
            text: Text to compare with keyword
            
        Returns:
            Similarity score (0-1)
        """
        if not text or len(text.strip()) == 0:
            return 0.0
        
        text_embedding = self._get_embedding(text)
        similarity = cosine_similarity(self.keyword_embedding, text_embedding)[0][0]
        return float(similarity)
    
    def _fetch_page(self, url: str) -> BeautifulSoup:
        """
        Fetch page content.
        
        Args:
            url: URL to fetch
            
        Returns:
            BeautifulSoup object or None
        """
        try:
            logging.info(f"Fetching: {url}")
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            if 'text/html' in response.headers.get('Content-Type', ''):
                return BeautifulSoup(response.text, 'html.parser')
            return None
            
        except Exception as e:
            logging.error(f"Error fetching {url}: {str(e)}")
            return None
    
    def _extract_links_with_context(self, soup: BeautifulSoup, base_url: str) -> List[Dict]:
        """
        Extract links with their surrounding context.
        
        Args:
            soup: BeautifulSoup object
            base_url: Base URL for resolving relative links
            
        Returns:
            List of dictionaries containing link info
        """
        links_info = []
        
        if soup is None:
            return links_info
        
        for link in soup.find_all('a', href=True):
            href = link['href']
            full_url = urljoin(base_url, href)
            
            if not self._is_valid_url(full_url):
                continue
            
            # Get link text
            link_text = link.get_text().strip()
            
            # Get surrounding context (parent element text)
            parent = link.parent
            context = parent.get_text().strip() if parent else ""
            
            # Get title attribute if exists
            title = link.get('title', '')
            
            # Combine all text for analysis
            combined_text = f"{link_text} {title} {context}"
            
            links_info.append({
                'url': full_url,
                'text': link_text,
                'context': context,
                'combined_text': combined_text,
                'title': title
            })
        
        return links_info
    
    def _is_valid_url(self, url: str) -> bool:
        """Check if URL is valid."""
        parsed = urlparse(url)
        return bool(parsed.netloc) and bool(parsed.scheme)
    
    def _rank_links(self, links_info: List[Dict]) -> List[Tuple[Dict, float]]:
        """
        Rank links based on BERT similarity scores.
        
        Args:
            links_info: List of link information dictionaries
            
        Returns:
            List of tuples (link_info, score) sorted by score
        """
        ranked_links = []
        
        for link_info in links_info:
            # Calculate similarity score
            score = self._calculate_similarity(link_info['combined_text'])
            ranked_links.append((link_info, score))
        
        # Sort by score (descending)
        ranked_links.sort(key=lambda x: x[1], reverse=True)
        
        return ranked_links
    
    def _check_page_content(self, soup: BeautifulSoup, url: str) -> float:
        """
        Check if the page content is relevant to the keyword.
        
        Args:
            soup: BeautifulSoup object
            url: Current URL
            
        Returns:
            Relevance score
        """
        if soup is None:
            return 0.0
        
        # Extract page text
        # Get title
        title = soup.find('title')
        title_text = title.get_text() if title else ""
        
        # Get main content (paragraphs and headers)
        headers = ' '.join([h.get_text() for h in soup.find_all(['h1', 'h2', 'h3'])])
        paragraphs = ' '.join([p.get_text() for p in soup.find_all('p')[:10]])
        
        page_text = f"{title_text} {headers} {paragraphs}"
        
        # Calculate similarity
        score = self._calculate_similarity(page_text)
        
        return score
    
    def crawl(self) -> List[Dict]:
        """
        Main crawling function using BERT to find relevant links.
        
        Returns:
            List of found relevant pages with their scores
        """
        logging.info("="*80)
        logging.info(f"Starting smart crawl for keyword: '{self.keyword}'")
        logging.info(f"Starting URL: {self.start_url}")
        logging.info(f"Max depth: {self.max_depth}")
        logging.info("="*80)
        
        # Start crawling from the initial URL
        self._crawl_recursive(self.start_url, depth=0)
        
        # Sort results by relevance score
        self.found_links.sort(key=lambda x: x['score'], reverse=True)
        
        logging.info(f"\nCrawling complete! Found {len(self.found_links)} relevant pages")
        
        return self.found_links
    
    def _crawl_recursive(self, url: str, depth: int):
        """
        Recursively crawl pages following the most relevant links.
        
        Args:
            url: Current URL to crawl
            depth: Current depth level
        """
        # Check termination conditions
        if depth > self.max_depth:
            logging.info(f"Max depth reached at: {url}")
            return
        
        if url in self.visited_urls:
            return
        
        self.visited_urls.add(url)
        
        # Fetch page
        soup = self._fetch_page(url)
        if soup is None:
            return
        
        # Check page relevance
        page_score = self._check_page_content(soup, url)
        logging.info(f"Page relevance score: {page_score:.4f} [Depth: {depth}]")
        
        # If page is relevant, save it
        if page_score > 0.5:  # Threshold for relevance
            page_data = {
                'url': url,
                'score': page_score,
                'depth': depth,
                'title': soup.find('title').get_text() if soup.find('title') else "No title",
                'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
            }
            self.found_links.append(page_data)
            logging.info(f"✓ RELEVANT PAGE FOUND: {page_data['title'][:60]}")
        
        # Extract and rank links
        links_info = self._extract_links_with_context(soup, url)
        ranked_links = self._rank_links(links_info)
        
        if ranked_links:
            logging.info(f"Found {len(ranked_links)} links, top scores:")
            for i, (link, score) in enumerate(ranked_links[:3]):
                logging.info(f"  {i+1}. [{score:.4f}] {link['text'][:50]}")
        
        # Follow the most relevant links (top 3)
        for link_info, score in ranked_links[:3]:
            next_url = link_info['url']
            
            if next_url not in self.visited_urls and score > 0.3:
                logging.info(f"\n→ Following link (score: {score:.4f}): {next_url}")
                time.sleep(self.delay)
                self._crawl_recursive(next_url, depth + 1)
    
    def save_results(self, filename: str = 'smart_crawl_results.txt'):
        """
        Save crawling results to a file.
        
        Args:
            filename: Output filename
        """
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(f"Smart Crawl Results\n")
                f.write(f"{'='*80}\n")
                f.write(f"Keyword: {self.keyword}\n")
                f.write(f"Start URL: {self.start_url}\n")
                f.write(f"Total Pages Found: {len(self.found_links)}\n")
                f.write(f"Total Pages Visited: {len(self.visited_urls)}\n")
                f.write(f"{'='*80}\n\n")
                
                for idx, page in enumerate(self.found_links, 1):
                    f.write(f"Result #{idx}\n")
                    f.write(f"URL: {page['url']}\n")
                    f.write(f"Title: {page['title']}\n")
                    f.write(f"Relevance Score: {page['score']:.4f}\n")
                    f.write(f"Depth: {page['depth']}\n")
                    f.write(f"Found at: {page['timestamp']}\n")
                    f.write(f"{'-'*80}\n\n")
            
            logging.info(f"Results saved to {filename}")
        except Exception as e:
            logging.error(f"Error saving results: {str(e)}")


def main():
    """
    Main function to run the smart crawler.
    """
    print("="*80)
    print("BERT-POWERED SMART WEB CRAWLER")
    print("="*80)
    print()
    
    # Get user input
    keyword = input("Enter keyword to search for: ").strip()
    if not keyword:
        print("Error: No keyword provided")
        return
    
    start_url = input("Enter starting URL: ").strip()
    if not start_url:
        print("Error: No URL provided")
        return
    
    use_tor = '.onion' in start_url
    if use_tor:
        print("\n⚠️  Detected .onion URL - Using Tor proxy")
        print("Make sure Tor is running on port 9050\n")
    
    max_depth = int(input("Maximum crawl depth (default 5): ") or 5)
    delay = float(input("Delay between requests in seconds (default 2): ") or 2)
    
    print("\nInitializing BERT model (this may take a moment)...\n")
    
    # Initialize and run crawler
    try:
        crawler = BERTSmartCrawler(
            keyword=keyword,
            start_url=start_url,
            max_depth=max_depth,
            use_tor=use_tor,
            delay=delay
        )
        
        # Start crawling
        results = crawler.crawl()
        
        # Display results
        print("\n" + "="*80)
        print("CRAWL COMPLETE")
        print("="*80)
        print(f"\nFound {len(results)} relevant pages for keyword: '{keyword}'")
        
        if results:
            print("\nTop Results:")
            for idx, page in enumerate(results[:5], 1):
                print(f"\n{idx}. {page['title'][:60]}")
                print(f"   URL: {page['url']}")
                print(f"   Relevance: {page['score']:.4f}")
                print(f"   Depth: {page['depth']}")
        else:
            print("\nNo relevant pages found. Try:")
            print("- Using a different keyword")
            print("- Starting from a different URL")
            print("- Increasing max depth")
        
        # Save results
        crawler.save_results()
        print(f"\nDetailed results saved to smart_crawl_results.txt")
        
    except KeyboardInterrupt:
        print("\n\nCrawling interrupted by user")
    except Exception as e:
        logging.error(f"Unexpected error: {str(e)}")
        print(f"\nError: {str(e)}")


if __name__ == "__main__":
    main()
