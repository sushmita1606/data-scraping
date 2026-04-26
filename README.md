# Multi-Source Scorer & Trust Scoring System

This project is a Python-based pipeline designed to scrape content from multiple sources (Blogs, YouTube, PubMed), extract structured metadata, and calculate a reliability trust score using a custom algorithm.

## Features

- **Multi-Source Scraping**: Support for Harvard Health Blogs, YouTube (including transcripts), and PubMed.
- **Trust Scoring Algorithm**: Calculates a score (0-1) based on author credibility, recency, domain authority, and citations.
- **Automatic Metadata Extraction**: Detects language, generates topic tags, and chunks content.
- **Abuse Prevention**: Logic to identify and penalize SEO spam or generic authors.

## Installation

1. Clone the repository.
2. Install dependencies:
   ```bash
   pip install requests beautifulsoup4 langdetect youtube-transcript-api spacy
   ```

## Usage

Run the main pipeline to generate the structured dataset:
```bash
python main.py
```
The output will be saved to `output/scraped_data.json`.

## Project Structure

- `scraper/`: Scripts for site-specific scraping logic.
- `scoring/`: Trust score formula and abuse prevention logic.
- `utils/`: Helpers for tagging, chunking, and language detection.
- `output/`: Generated JSON dataset.
- `docs/`: Assignment report.

## Tools Used

- **BeautifulSoup**: HTML parsing.
- **youtube-transcript-api**: Video transcript extraction.
- **langdetect**: Language identification.
- **Python Standard Library**: For scoring logic and data manipulation.
