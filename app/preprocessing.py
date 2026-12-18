
import re
import html


def clean_email_text(text: str) -> str:
    """Clean basic formatting noise without changing meaning."""

    if not text:
        return ""

    # Decode HTML entities
    text = html.unescape(text)

    # Remove HTML tags
    text = re.sub(r"<[^>]+>", " ", text)

    # Remove URLs
    text = re.sub(r"https?://\S+|www\.\S+", " ", text)

    # Normalize whitespace
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def remove_quoted_replies(text: str) -> str:
    """Remove common quoted email history."""

    markers = [
        r"\nOn .+wrote:\s*",
        r"\nFrom:\s*.+",
        r"\n-{2,}\s*Original Message\s*-{2,}",
        r"\n_{5,}",
    ]

    for marker in markers:
        match = re.search(
            marker,
            text,
            flags=re.IGNORECASE
        )

        if match:
            text = text[:match.start()]

    return text.strip()


def preprocess_email(subject: str, body: str) -> dict:
    """Prepare email text for entity extraction."""

    clean_subject = clean_email_text(subject)

    clean_body = clean_email_text(body)

    main_body = remove_quoted_replies(clean_body)

    full_text = f"{clean_subject}. {main_body}".strip()

    return {
        "subject": clean_subject,
        "body": main_body,
        "full_text": full_text
    }
