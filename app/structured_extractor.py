
import re


# Each pattern returns the exact matched text and its character positions.
PATTERNS = {
    "email address": re.compile(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    ),

    "phone number": re.compile(
        r"(?<!\w)(?:\+?\d{1,3}[\s.-]?)?"
        r"(?:\(?\d{2,5}\)?[\s.-]?)"
        r"\d{3,5}[\s.-]?\d{3,5}(?!\w)"
    ),

    "monetary amount": re.compile(
        r"(?<!\w)(?:"
        r"(?:USD|INR|EUR|GBP|AUD|CAD)\s*"
        r"\d[\d,]*(?:\.\d{1,2})?"
        r"|[$₹€£]\s*\d[\d,]*(?:\.\d{1,2})?"
        r")(?!\w)",
        re.IGNORECASE
    ),

    "percentage": re.compile(
        r"(?<!\w)\d+(?:\.\d+)?\s*%"
    ),

    "duration": re.compile(
        r"\b\d+(?:\.\d+)?\s*"
        r"(?:seconds?|minutes?|hours?|days?|weeks?|months?|years?)\b",
        re.IGNORECASE
    ),

    "date": re.compile(
        r"\b(?:"
        r"\d{4}-\d{1,2}-\d{1,2}"
        r"|"
        r"\d{1,2}[/-]\d{1,2}[/-]\d{2,4}"
        r"|"
        r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|"
        r"May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|"
        r"Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
        r"\s+\d{1,2}(?:st|nd|rd|th)?"
        r"(?:,\s*\d{4})?"
        r")\b",
        re.IGNORECASE
    )
}



def extract_structured_entities(text: str) -> list:
    """Extract structured information using regular expressions."""

    if not text:
        return []

    results = []

    # Process phone numbers last to avoid matching dates,
    # currency amounts or other structured numeric values.
    ordered_patterns = [
        (label, pattern)
        for label, pattern in PATTERNS.items()
        if label != "phone number"
    ]

    ordered_patterns.append(
        ("phone number", PATTERNS["phone number"])
    )

    for label, pattern in ordered_patterns:

        for match in pattern.finditer(text):

            start = match.start()
            end = match.end()

            # Avoid phone matches overlapping other structured entities.
            if label == "phone number":
                overlaps = any(
                    start < item["end"] and end > item["start"]
                    for item in results
                )

                if overlaps:
                    continue

            results.append({
                "text": match.group().strip(),
                "label": label,
                "start": start,
                "end": end,
                "score": 1.0,
                "source": "regex"
            })

    return results


def combine_entities(gliner_entities: list, regex_entities: list) -> list:
    """
    Combine GLiNER and regex results.

    Structured regex matches take priority when their spans overlap
    with GLiNER results. Exact duplicate spans are removed.
    """

    combined = []

    # Add regex results first because their patterns target
    # structured information directly.
    combined.extend(regex_entities)

    for entity in gliner_entities:

        start = entity["start"]
        end = entity["end"]

        # Skip GLiNER entities overlapping a structured regex match.
        overlaps_regex = any(
            start < regex_entity["end"]
            and end > regex_entity["start"]
            for regex_entity in regex_entities
        )

        if overlaps_regex:
            continue

        combined.append({
            **entity,
            "source": "gliner"
        })

    # Remove exact duplicate spans with the same normalized label.
    unique = {}
    for entity in combined:

        key = (
            entity["start"],
            entity["end"],
            entity["label"].casefold()
        )

        if key not in unique:
            unique[key] = entity

    # Return entities in the order they appear in the email.
    return sorted(
        unique.values(),
        key=lambda item: (item["start"], item["end"])
    )
