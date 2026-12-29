from myanmartools import ZawgyiDetector
from myanmar import converter

# Initialize Google's Zawgyi Detector
detector = ZawgyiDetector()


def sanitize_and_normalize(text: str) -> str:
    """
    Sanitizes input text and automatically converts Zawgyi encoding 
    to standard Myanmar Unicode.
    """
    if not text:
        return ""

    cleaned = text.strip()

    try:
        # Check if the text is Zawgyi encoded (probability score > 0.8)
        zawgyi_score = detector.get_zawgyi_probability(cleaned)
        if zawgyi_score > 0.8:
            cleaned = converter.convert(cleaned, "zawgyi", "unicode")
    except Exception:
        # Pass through if input is ASCII/English or conversion isn't needed
        pass

    return cleaned
