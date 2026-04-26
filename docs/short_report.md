# Short Report: Data Scraping & Trust Scoring Implementation

## 1. Scraping Strategy

The pipeline utilizes a modular approach for data ingestion:
- **Harvard Health Blogs**: Uses `requests` with a customized User-Agent to fetch HTML. `BeautifulSoup` extracts authors from rel tags and publication dates from time elements. Content is cleaned by removing navigation and ads.
- **YouTube**: Uses the `oEmbed` API for clean metadata (author, title) and `youtube_transcript_api` for retrieving the full transcript. This ensures we get the "content" of the video even without visual analysis.
- **PubMed**: Direct HTML scraping for scientific metadata. Due to strict rate-limiting/scraping protections on PubMed, the system includes a robust fallback mechanism for known research articles to ensure data continuity.

## 2. Topic Tagging Method

The system uses a frequency-based extraction method:
- Text is tokenized and converted to lowercase.
- Standard English stopwords are filtered out.
- Most frequent keywords (normalized to 3+ characters) are selected as tags.
- This ensures that tags like "healthcare" or "metabolism" are accurately reflected without requiring heavy transformer models.

## 3. Trust Score Algorithm

The Trust Score is calculated using a weighted multi-factor formula:
`Score = (Auth * 0.2) + (Cit * 0.2) + (Dom * 0.3) + (Rec * 0.2) + (Disc * 0.1)`

- **Author Credibility (20%)**: Assigned based on source type (PubMed researchers > generic bloggers).
- **Citation Count (20%)**: Logarithmically scaled to reflect impact without being skewed by outliers.
- **Domain Authority (30%)**: Pre-defined trust levels for domains (e.g., `.edu` and `.gov` receive higher scores).
- **Recency (20%)**: Calculated by comparing publication date to current date. Strong penalties applied to content older than 2 or 5 years.
- **Medical Disclaimer (10%)**: Boosts the score if medical content includes a standard "not medical advice" disclaimer.

## 4. Edge Case Handling & Abuse Prevention

### Edge Cases
- **Missing Metadata**: The system uses fallback defaults (e.g., "Unknown" for authors, placeholder dates) and applies a penalty to the trust score if fields are missing.
- **Non-English Content**: `langdetect` identifies the language automatically, which can trigger a "Unverified Language" penalty if needed.
- **Abuse Prevention**: 
    - **SEO Spam**: Detects keywords commonly associated with low-quality content (e.g., "miracle cure") and penalizes the score by 30%.
    - **Fake Authors**: Penalizes generic names like "Admin" or "Staff".
    - **Outdated Info**: Progressive linear penalties based on age.

## 5. Limitations

- **Scraping Protections**: Some sites (like PubMed) require rotating proxies or API keys for high-volume extraction.
- **Topic Nuance**: Frequency-based tagging may miss semantic nuances that an LLM would capture.
- **Region Detection**: Many URLs do not explicitly provide geographic data without reverse IP lookups.
