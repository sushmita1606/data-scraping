from langdetect import detect, DetectorFactory

# Set seed for consistent results
DetectorFactory.seed = 0

def detect_language(text):
    """
    Detects the language of the given text.
    Returns 'en' by default if detection fails.
    """
    if not text or len(text.strip()) < 5:
        return "unknown"
    try:
        return detect(text)
    except Exception:
        return "unknown"
