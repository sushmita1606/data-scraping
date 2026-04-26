import requests
from bs4 import BeautifulSoup
import datetime
import re

def scrape_harvard_blog(url):
    """
    Scrapes a Harvard Health blog post.
    """
    try:
        response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 1. Author
        # Harvard blogs usually have author in a specific class or near the title
        author = "Unknown"
        author_tag = soup.find('a', {'rel': 'author'}) or soup.find('div', class_='author-name')
        if author_tag:
            author = author_tag.get_text().strip()
            
        # 2. Published Date
        # Format often: August 9, 2024 or similar in a <time> tag
        published_date = None
        time_tag = soup.find('time')
        if time_tag and time_tag.get('datetime'):
            published_date_str = time_tag.get('datetime').split('T')[0]
            published_date = datetime.datetime.strptime(published_date_str, '%Y-%m-%d').date()
        else:
            # Fallback: look for text like "Published: August 9, 2024"
            date_text = soup.find(text=re.compile(r'\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},\s+\d{4}\b'))
            if date_text:
                match = re.search(r'([A-Za-z]+ \d{1,2}, \d{4})', date_text)
                if match:
                    published_date = datetime.datetime.strptime(match.group(1), '%B %d, %Y').date()

        # 3. Content
        # Main content is usually in a div with id/class 'content' or 'article-body'
        content_div = soup.find('div', class_='content-body') or soup.find('div', class_='entry-content')
        content_text = ""
        if content_div:
            # Remove scripts, styles, navigation, ads
            for tag in content_div(['script', 'style', 'nav', 'aside']):
                tag.decompose()
            content_text = content_div.get_text(separator='\n').strip()
        
        # 4. Medical Disclaimer
        # Harvard health usually has a footer disclaimer
        has_disclaimer = False
        disclaimer_text = soup.find(text=re.compile(r'medical advice|not intended to be a substitute', re.I))
        if disclaimer_text:
            has_disclaimer = True
            
        return {
            "source_url": url,
            "source_type": "blog",
            "author": author,
            "published_date": published_date.isoformat() if published_date else "",
            "content": content_text,
            "title": soup.title.string if soup.title else "",
            "has_medical_disclaimer": has_disclaimer,
            "domain_authority": 0.9 # Harvard is high
        }
    except Exception as e:
        print(f"Error scraping {url}: {e}")
        return None
