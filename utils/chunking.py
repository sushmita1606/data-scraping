def chunk_content(text, max_chunk_size=1000):
    """
    Splits text into chunks (paragraphs). 
    If a paragraph is too long, it could be further split, but for this 
    assignment, we'll stick to paragraph-level units as requested.
    """
    if not text:
        return []
    
    # Split by double newlines or single newlines that look like paragraphs
    paragraphs = [p.strip() for p in text.split('\n') if p.strip()]
    
    # For very long paragraphs, we could implement further splitting, 
    # but the assignment example shows paragraphs.
    return paragraphs
