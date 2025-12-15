# Tor Web Crawler

A Python-based web crawler designed to navigate Tor hidden services (.onion sites).

## ⚠️ Legal and Ethical Warning

**IMPORTANT**: This tool is for educational purposes only. You must:

- Only crawl sites you have explicit permission to access
- Respect robots.txt and site terms of service
- Comply with all local, national, and international laws
- Never use this for illegal activities
- Be aware that many dark web sites contain illegal content

## Prerequisites

1. **Install Tor Browser or Tor Service**
   - macOS: `brew install tor`
   - Start Tor: `tor` or `brew services start tor`
   - Tor will run a SOCKS proxy on `127.0.0.1:9050` by default

2. **Python 3.7+**

## Installation

```bash
# Install dependencies
pip install -r requirements.txt
```

## Usage

```bash
# Run the crawler
python crawler.py
```

The crawler will prompt you for:
- The .onion URL to start crawling
- Maximum number of pages to crawl
- Delay between requests (recommended: 2-5 seconds)

## Features

- ✅ Tor network integration via SOCKS proxy
- ✅ Respectful crawling with configurable delays
- ✅ Robust error handling
- ✅ Logging to file and console
- ✅ Data extraction (titles, text, links)
- ✅ Results saved to text file
- ✅ Handles interruptions gracefully

## Output

- `crawler.log` - Detailed crawling logs
- `crawl_results.txt` - Extracted data from crawled pages

## Configuration

Edit the `TorWebCrawler` initialization in `crawler.py`:

```python
crawler = TorWebCrawler(
    start_url="http://example.onion",
    max_pages=50,        # Maximum pages to crawl
    delay=2              # Seconds between requests
)
```

## Troubleshooting

**"Connection refused" error:**
- Make sure Tor is running: `tor` or `brew services start tor`
- Check Tor is listening on port 9050: `lsof -i :9050`

**Timeout errors:**
- .onion sites can be slow; increase timeout in the code
- Some sites may be offline

**Import errors:**
- Reinstall dependencies: `pip install -r requirements.txt --force-reinstall`

## Responsible Use Guidelines

1. **Rate Limiting**: Use appropriate delays (2-5 seconds minimum)
2. **Respect Privacy**: Don't store personal information
3. **Legal Compliance**: Only access legal content
4. **Resource Consideration**: .onion sites often have limited resources
5. **Attribution**: Identify your crawler in the User-Agent

## License

Educational use only. Use at your own risk.
