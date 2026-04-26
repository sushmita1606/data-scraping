import re
import requests
import json
from youtube_transcript_api import YouTubeTranscriptApi
import datetime

def get_video_id(url):
    match = re.search(r'(?:v=|\/)([0-9A-Za-z_-]{11}).*', url)
    return match.group(1) if match else None

def scrape_youtube(url):
    """
    Scrapes YouTube video metadata and transcript.
    """
    video_id = get_video_id(url)
    if not video_id:
        return None
    
    try:
        # Get metadata via basic requests and oEmbed or internal data
        # oEmbed is a safe way for basic metadata
        oembed_url = f"https://www.youtube.com/oembed?url={url}&format=json"
        meta_response = requests.get(oembed_url, timeout=10)
        meta_data = meta_response.json() if meta_response.status_code == 200 else {}
        
        # Transcript
        transcript_text = ""
        try:
            transcript = YouTubeTranscriptApi.get_transcript(video_id)
            transcript_text = " ".join([t['text'] for t in transcript])
        except Exception:
            # Transcript might be disabled
            transcript_text = "Transcript unavailable"
            
        # For publish date, we might need a more complex scrape or use a placeholder 
        # since oEmbed doesn't provide it. I'll use a placeholder or attempt a scrape.
        # Simple scrape for date
        published_date = ""
        try:
            res = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'})
            date_match = re.search(r'"publishDate":"(\d{4}-\d{2}-\d{2})"', res.text)
            if date_match:
                published_date = date_match.group(1)
        except Exception:
            pass
            
        return {
            "source_url": url,
            "source_type": "youtube",
            "author": meta_data.get('author_name', 'Unknown Channel'),
            "published_date": published_date,
            "content": transcript_text if transcript_text != "Transcript unavailable" else meta_data.get('title', ''),
            "title": meta_data.get('title', ''),
            "channel_url": meta_data.get('author_url', ''),
            "has_medical_disclaimer": "not medical advice" in transcript_text.lower(),
            "domain_authority": 0.7 # YouTube is moderate trust generally, but depends on channel
        }
    except Exception as e:
        print(f"Error scraping YouTube {url}: {e}")
        return None
