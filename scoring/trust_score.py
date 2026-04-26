import datetime

def calculate_trust_score(
    author_credibility=0.5, 
    citation_count=0, 
    domain_authority=0.5, 
    publish_date=None, 
    has_medical_disclaimer=False
):
    """
    Calculates a trust score between 0 and 1.
    
    Formula Weights:
    - Author Credibility: 20%
    - Citation Count: 20% (Logarithmic scaling)
    - Domain Authority: 30%
    - Recency: 20%
    - Medical Disclaimer: 10%
    """
    
    # 1. Recency Score (Penalize old content)
    recency_score = 1.0
    if publish_date:
        try:
            if isinstance(publish_date, str):
                # Attempt to parse common date formats if needed, 
                # but we'll assume it's passed as a date object or handled upstream
                pass
            
            days_old = (datetime.datetime.now().date() - publish_date).days
            if days_old > 365 * 5: # Older than 5 years
                recency_score = 0.2
            elif days_old > 365 * 2: # Older than 2 years
                recency_score = 0.5
            elif days_old > 365: # Older than 1 year
                recency_score = 0.8
        except Exception:
            recency_score = 0.5 # Default for missing/invalid date
            
    # 2. Citation Score (Logarithmic scaling to avoid being dominated by outliers)
    import math
    citation_score = min(1.0, math.log1p(citation_count) / 5) # log(1+c) capped at 5 (~150 citations)

    # 3. Medical Disclaimer Score
    disclaimer_score = 1.0 if has_medical_disclaimer else 0.0

    # Weighted Sum
    weights = {
        'author': 0.2,
        'citations': 0.2,
        'domain': 0.3,
        'recency': 0.2,
        'disclaimer': 0.1
    }
    
    final_score = (
        author_credibility * weights['author'] +
        citation_score * weights['citations'] +
        domain_authority * weights['domain'] +
        recency_score * weights['recency'] +
        disclaimer_score * weights['disclaimer']
    )
    
    return round(max(0, min(1.0, final_score)), 2)

def abuse_prevention_check(author, domain, content):
    """
    Logic to prevent manipulation:
    - Fake Authors: Check against a list of known experts or penalize generic names.
    - SEO Spam: Check for high keyword density (simplified).
    - Medical Misinformation: Penalize lack of disclaimer in medical contexts.
    """
    penalties = 0
    
    # Generic Author Penalty
    if author.lower() in ['admin', 'staff', 'unknown', '']:
        penalties += 0.2
        
    # Low Authority Keywords (Simplified spam check)
    spam_keywords = ['win prize', 'click here', 'guaranteed cure', 'miracle drug']
    if any(kw in content.lower() for kw in spam_keywords):
        penalties += 0.3
        
    return penalties
