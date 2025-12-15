# BERT-Powered Smart Crawler

An intelligent web crawler that uses BERT (Bidirectional Encoder Representations from Transformers) to find pages relevant to a specific keyword by intelligently predicting which links to follow.

## 🧠 How It Works

1. **BERT Embeddings**: Converts your keyword and link text into semantic vector representations
2. **Similarity Scoring**: Calculates cosine similarity between keyword and each link's context
3. **Smart Navigation**: Follows the top 3 most relevant links at each page
4. **Depth-First Search**: Recursively crawls following the most promising paths
5. **Relevance Filtering**: Only saves pages with similarity score > 0.5

## 🚀 Features

- ✅ BERT-based semantic understanding (not just keyword matching)
- ✅ Intelligent link prediction and ranking
- ✅ Tor network support for .onion sites
- ✅ Configurable crawl depth
- ✅ Relevance scoring for all found pages
- ✅ Context-aware link analysis
- ✅ Detailed logging and results

## 📦 Installation

```bash
# Install dependencies (including BERT)
pip install -r requirements.txt

# This will download:
# - PyTorch (deep learning framework)
# - Transformers (Hugging Face BERT model)
# - scikit-learn (similarity calculations)
```

**Note**: First run will download the BERT model (~400MB), which takes a few minutes.

## 🎯 Usage

### Basic Usage

```bash
python smart_crawler.py
```

The script will prompt you for:
- **Keyword**: What you're searching for (e.g., "machine learning", "bitcoin")
- **Starting URL**: Where to begin crawling
- **Max Depth**: How many levels deep to crawl (default: 5)
- **Delay**: Seconds between requests (default: 2)

### Example Session

```
Enter keyword to search for: cryptocurrency
Enter starting URL: http://example.onion
Maximum crawl depth (default 5): 5
Delay between requests in seconds (default 2): 2

Initializing BERT model...
Starting smart crawl for keyword: 'cryptocurrency'
...
```

### Programmatic Usage

```python
from smart_crawler import BERTSmartCrawler

# Initialize crawler
crawler = BERTSmartCrawler(
    keyword="artificial intelligence",
    start_url="https://example.com",
    max_depth=5,
    use_tor=False,  # Set True for .onion sites
    delay=2.0
)

# Run crawling
results = crawler.crawl()

# Results are automatically ranked by relevance
for result in results:
    print(f"{result['title']}: {result['score']:.4f}")
    print(f"URL: {result['url']}")

# Save results
crawler.save_results('my_results.txt')
```

## 🎓 How BERT Makes It Smarter

Traditional crawlers use exact keyword matching:
- "crypto" won't match "cryptocurrency"
- Misses related concepts like "blockchain", "digital currency"

BERT understands semantic meaning:
- "crypto" → links about "cryptocurrency", "bitcoin", "blockchain"
- "AI" → links about "machine learning", "neural networks", "deep learning"
- "car" → links about "automobile", "vehicle", "automotive"

## 📊 Output Files

### `smart_crawl_results.txt`
Contains all relevant pages found, sorted by relevance score:
```
Result #1
URL: http://example.com/page
Title: Introduction to Cryptocurrency
Relevance Score: 0.8534
Depth: 2
Found at: 2025-12-15 10:30:45
```

### `smart_crawler.log`
Detailed crawling logs including:
- URLs visited
- Similarity scores for each link
- Decision-making process
- Errors and warnings

## ⚙️ Configuration

### Adjusting Relevance Threshold

Edit `smart_crawler.py` to change when a page is considered relevant:

```python
if page_score > 0.5:  # Change this threshold (0.0-1.0)
    # Save page as relevant
```

### Adjusting Number of Links to Follow

Change how many top links to follow per page:

```python
for link_info, score in ranked_links[:3]:  # Change [:3] to [:5] for more links
```

### Using Different BERT Models

Change the model for different languages or performance:

```python
# Smaller, faster model
self.model = BertModel.from_pretrained('bert-base-uncased')

# Larger, more accurate model
self.model = BertModel.from_pretrained('bert-large-uncased')

# Multilingual model
self.model = BertModel.from_pretrained('bert-base-multilingual-cased')
```

## 🔍 Troubleshooting

**BERT model download fails:**
```bash
# Manual download
python -c "from transformers import BertModel; BertModel.from_pretrained('bert-base-uncased')"
```

**Out of memory errors:**
- Use a smaller BERT model
- Reduce max_depth
- Close other applications

**Tor connection issues:**
```bash
# Make sure Tor is running
brew services start tor
# Or
tor
```

**No relevant results found:**
- Try a different starting URL closer to your topic
- Increase max_depth
- Use more specific keywords
- Check the logs to see what's being crawled

## 🔬 Advanced Features

### Keyword Phrases
Use multi-word phrases for better semantic matching:
```
Keyword: "quantum computing applications"
```

### Domain Filtering
Modify to stay within specific domains:
```python
def _is_valid_url(self, url: str) -> bool:
    parsed = urlparse(url)
    # Only follow links within same domain
    return parsed.netloc == urlparse(self.start_url).netloc
```

### Custom Scoring
Add your own scoring logic:
```python
def _calculate_custom_score(self, link_info, page_score):
    bert_score = self._calculate_similarity(link_info['text'])
    # Add custom factors
    if 'forum' in link_info['url']:
        bert_score *= 1.2  # Boost forum links
    return bert_score
```

## 📈 Performance

- **Speed**: ~2-5 seconds per page (including BERT inference)
- **Memory**: ~2GB RAM (for BERT model)
- **Accuracy**: Depends on keyword specificity and content quality

## ⚠️ Legal Reminder

Only use this tool:
- On sites you have permission to crawl
- In compliance with robots.txt
- For legal and ethical purposes
- With respect for server resources

## 🤝 Comparison with Basic Crawler

| Feature | Basic Crawler | Smart Crawler |
|---------|--------------|---------------|
| Link Selection | Random/All | BERT-ranked |
| Semantic Understanding | ❌ | ✅ |
| Finds Related Concepts | ❌ | ✅ |
| Relevance Scoring | ❌ | ✅ |
| Efficiency | Low | High |

## 📚 Dependencies Explained

- **torch**: PyTorch deep learning framework for BERT
- **transformers**: Hugging Face library with pre-trained BERT
- **scikit-learn**: Cosine similarity calculations
- **numpy**: Numerical operations on embeddings
- **beautifulsoup4**: HTML parsing
- **requests**: HTTP requests

## 🎯 Best Use Cases

1. **Research**: Finding academic papers on specific topics
2. **Market Research**: Discovering competitor pages
3. **Content Discovery**: Finding relevant blog posts or articles
4. **Dark Web Research**: Locating specific .onion services (legally)
5. **SEO Analysis**: Finding semantically related content

## License

Educational and research use only.
