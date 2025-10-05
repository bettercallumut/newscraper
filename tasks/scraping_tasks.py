from ..celery_worker import celery_app
from ..scrapers.news_scraper import scrape_anadolu_agency, scrape_article_full_text
from ..analysis.gemini_analyzer import GeminiAnalyzer
from ..config import GEMINI_API_KEY
from ..database import get_database
import hashlib
import json

@celery_app.task(name='chronos.tasks.scrape_and_analyze')
def scrape_and_analyze_task():
    """
    A Celery task that scrapes news from all configured sources, checks for
    new articles, and triggers the analysis for each one.
    """
    print("Starting scrape and analyze task...")
    db = get_database()
    if db is None:
        print("Error: Database connection is not available.")
        return "Database connection failed."

    articles = scrape_anadolu_agency()
    if not articles:
        print("No articles found by scraper.")
        return "No articles found."

    new_articles_count = 0
    for article in articles:
        # Create a unique ID based on the URL to check for duplicates
        article_hash = hashlib.sha256(article['url'].encode('utf-8')).hexdigest()
        
        # Check if an article with this hash already exists
        if db.analyzed_articles.find_one({"_id": article_hash}):
            print(f"Article already processed: {article['url']}")
            continue

        # If it's a new article, trigger the analysis task
        print(f"New article found: {article['url']}. Triggering analysis.")
        analyze_article_task.delay(article, article_hash)
        new_articles_count += 1

    summary = f"Found {len(articles)} articles, {new_articles_count} were new. Analysis tasks triggered."
    print(summary)
    return summary


@celery_app.task(name='chronos.tasks.analyze_article')
def analyze_article_task(article_data: dict, article_hash: str):
    """
    A Celery task to scrape the full text of an article, analyze it using
    the Gemini Analyzer, and save the result to the database.
    
    Args:
        article_data: A dictionary containing the 'headline' and 'url'.
        article_hash: The SHA256 hash of the article URL, used as the document ID.
    """
    print(f"Analyzing article: {article_data['headline']}")
    db = get_database()
    if db is None:
        print(f"Error analyzing {article_data['url']}: Database connection not available.")
        return

    # 1. Scrape the full text of the article
    full_text = scrape_article_full_text(article_data['url'])
    if not full_text:
        print(f"Failed to scrape full text for: {article_data['url']}")
        return

    # 2. Call the Gemini Analyzer
    if not GEMINI_API_KEY:
        print("Error: GEMINI_API_KEY is not set. Cannot perform analysis.")
        return

    analyzer = GeminiAnalyzer(api_key=GEMINI_API_KEY)
    analysis_result = analyzer.analyze_text(
        full_text=full_text,
        source_url=article_data['url'],
        source_type='News',
        headline=article_data['headline']
    )

    if "error" in analysis_result:
        print(f"Failed to analyze article {article_data['url']}: {analysis_result['error']}")
        return

    # 3. Save the results to MongoDB
    # Use the article_hash as the document _id to prevent duplicates
    analysis_result['_id'] = article_hash
    db.analyzed_articles.insert_one(analysis_result)
    
    print(f"Successfully analyzed and saved article: {article_data['headline']}")
    return f"Analysis complete for: {article_data['headline']}"