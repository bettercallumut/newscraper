import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urlparse

def scrape_anadolu_agency():
    """
    Scrapes the main page of Anadolu Agency (Turkish version) for news headlines and URLs.
    """
    url = "https://www.aa.com.tr/tr"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    try:
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Error fetching the URL: {e}")
        return []

    soup = BeautifulSoup(response.content, 'html.parser')
    
    articles = []
    processed_urls = set()

    news_categories = [
        'gundem', 'dunya', 'ekonomi', 'spor', 'analiz', 'kultur', 'politika',
        'bilim-teknoloji', 'egitim', 'yasam', 'saglik', 'dosya-haber',
        'gazze-protestolari', 'insana-dair'
    ]
    category_pattern = '|'.join(news_categories)
    article_pattern = re.compile(rf'^\/tr\/({category_pattern})\/.+\/\d+$')

    for a in soup.find_all('a', href=True):
        href = a['href']
        path = urlparse(href).path

        if article_pattern.match(path):
            if href.startswith('http'):
                full_url = href
            else:
                full_url = f"https://www.aa.com.tr{href}"

            if full_url not in processed_urls:
                headline = a.get_text(strip=True)
                if headline:
                    articles.append({
                        "headline": headline,
                        "url": full_url
                    })
                    processed_urls.add(full_url)

    return articles

def scrape_article_full_text(url: str) -> str:
    """
    Scrapes the full text content of a single news article from its URL.
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    try:
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Error fetching article URL {url}: {e}")
        return ""

    soup = BeautifulSoup(response.content, 'html.parser')
    
    # Based on reconnaissance, the main article content is in a div with class 'article-body'
    article_body = soup.find('div', class_='article-body')
    
    if article_body:
        # Extract text from all paragraph tags within the article body
        paragraphs = article_body.find_all('p')
        full_text = "\n".join([p.get_text(strip=True) for p in paragraphs])
        return full_text
    
    return ""

if __name__ == '__main__':
    scraped_articles = scrape_anadolu_agency()
    if scraped_articles:
        print(f"Found {len(scraped_articles)} articles:")
        for article in scraped_articles:
            print(f"- {article['headline']}: {article['url']}")
    else:
        print("No articles found.")