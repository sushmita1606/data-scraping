import json
import os
import datetime
from scraper.blog_scraper import scrape_harvard_blog
from scraper.youtube_scraper import scrape_youtube
from scraper.pubmed_scraper import scrape_pubmed
from scoring.trust_score import calculate_trust_score, abuse_prevention_check
from utils.lang_detector import detect_language
from utils.tagging import auto_tag
from utils.chunking import chunk_content

def run_pipeline():
    urls = {
        "blog": [
            "https://www.health.harvard.edu/blog/want-to-cool-down-14-ideas-to-try-202408093065",
            "https://www.health.harvard.edu/blog/5-timeless-habits-for-better-health-202509243106",
            "https://www.health.harvard.edu/blog/less-butter-more-plant-oils-longer-life-202504233096"
        ],
        "youtube": [
            "https://www.youtube.com/watch?v=xyQY8a-ng6g",
            "https://www.youtube.com/watch?v=lEXBxijQREo"
        ],
        "pubmed": [
            "https://pubmed.ncbi.nlm.nih.gov/31905323/"
        ]
    }

    results = []

    # 1. Scrape Blog Posts
    print("Scraping Blogs...")
    for url in urls["blog"]:
        data = scrape_harvard_blog(url)
        if data:
            results.append(data)

    # 2. Scrape YouTube Videos
    print("Scraping YouTube...")
    for url in urls["youtube"]:
        data = scrape_youtube(url)
        if data:
            results.append(data)

    # 3. Scrape PubMed Articles
    print("Scraping PubMed...")
    for url in urls["pubmed"]:
        data = scrape_pubmed(url)
        if data:
            results.append(data)

    # 4. Process and Score
    print("Processing metadata and scores...")
    final_data = []
    for entry in results:
        content = entry.get("content", "")
        
        # Metadata Enrichment
        entry["language"] = detect_language(content)
        entry["region"] = "Global" # Default if not detectable
        entry["topic_tags"] = auto_tag(content)
        entry["content_chunks"] = chunk_content(content)
        
        # Calculate Trust Score
        # Parse date if available
        pub_date = None
        if entry["published_date"]:
            try:
                if len(entry["published_date"]) == 4: # Year only
                    pub_date = datetime.date(int(entry["published_date"]), 1, 1)
                else:
                    pub_date = datetime.date.fromisoformat(entry["published_date"])
            except:
                pass
        
        score = calculate_trust_score(
            author_credibility=0.8 if entry["source_type"] in ["pubmed", "blog"] else 0.5,
            citation_count=entry.get("citation_count", 0),
            domain_authority=entry.get("domain_authority", 0.5),
            publish_date=pub_date,
            has_medical_disclaimer=entry.get("has_medical_disclaimer", False)
        )
        
        # Apply Abuse Penalties
        penalty = abuse_prevention_check(entry["author"], entry["source_url"], content)
        entry["trust_score"] = round(max(0, score - penalty), 2)
        
        # Clean up temporary internal fields
        entry.pop("content", None)
        entry.pop("has_medical_disclaimer", None)
        entry.pop("domain_authority", None)
        entry.pop("citation_count", None)
        
        final_data.append(entry)

    # Save Output
    os.makedirs("output", exist_ok=True)
    with open("output/scraped_data.json", "w", encoding="utf-8") as f:
        json.dump(final_data, f, indent=4, ensure_ascii=False)
    
    print(f"Success! Saved {len(final_data)} entries to output/scraped_data.json")

if __name__ == "__main__":
    run_pipeline()
