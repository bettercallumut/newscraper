import pytest
import requests_mock
from chronos.scrapers.news_scraper import scrape_anadolu_agency

def test_scrape_anadolu_agency_success():
    """
    Tests the successful scraping of articles from a mocked Anadolu Agency homepage.
    """
    mock_html = """
    <html>
        <body>
            <a href="/tr/dunya/some-world-news/12345">World News Headline</a>
            <a href="https://www.aa.com.tr/tr/ekonomi/some-economy-news/67890">Economy News Headline</a>
            <a href="/tr/spor/not-a-real-article-link/">Invalid Link</a>
            <a href="/tr/kultur/a-culture-piece/54321">Culture News Headline</a>
            <a href="/en/english-news/another-article/11223">English link - should be ignored</a>
        </body>
    </html>
    """
    
    adapter = requests_mock.Adapter()
    adapter.register_uri('GET', 'https://www.aa.com.tr/tr', text=mock_html)
    
    session = requests_mock.Mocker()
    session.start()
    session.get('https://www.aa.com.tr/tr', text=mock_html)

    articles = scrape_anadolu_agency()
    
    session.stop()
    
    assert len(articles) == 3
    assert articles[0]['headline'] == "World News Headline"
    assert articles[0]['url'] == "https://www.aa.com.tr/tr/dunya/some-world-news/12345"
    assert articles[1]['headline'] == "Economy News Headline"
    assert articles[1]['url'] == "https://www.aa.com.tr/tr/ekonomi/some-economy-news/67890"
    assert articles[2]['headline'] == "Culture News Headline"
    assert articles[2]['url'] == "https://www.aa.com.tr/tr/kultur/a-culture-piece/54321"

def test_scrape_anadolu_agency_no_articles():
    """
    Tests the scraper's behavior when the homepage contains no valid article links.
    """
    mock_html = """
    <html>
        <body>
            <a href="/tr/about-us">About Us</a>
            <a href="/tr/contact">Contact</a>
        </body>
    </html>
    """
    
    with requests_mock.Mocker() as m:
        m.get('https://www.aa.com.tr/tr', text=mock_html)
        articles = scrape_anadolu_agency()
        
    assert len(articles) == 0

def test_scrape_anadolu_agency_request_fails():
    """
    Tests the scraper's error handling when the HTTP request fails.
    """
    with requests_mock.Mocker() as m:
        m.get('https://www.aa.com.tr/tr', status_code=500)
        articles = scrape_anadolu_agency()
        
    assert len(articles) == 0