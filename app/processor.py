
import json
import os
from datetime import datetime, timezone

from app.extractor import extract_entities
from app.embeddings import generate_embedding

DATA_DIR = "data"
EMAIL_STORE = os.path.join(DATA_DIR, "processed_emails.jsonl")


def process_email(
    email_id: str,
    customer_id: str,
    body: str,
    subject: str = "",
    sender: str = ""
):
    os.makedirs(DATA_DIR, exist_ok=True)

    if not body or not body.strip():
        raise ValueError("Email body cannot be empty")

    full_text = f"Subject: {subject}\n\n{body}" if subject else body

    # Step 1: Extract entities using GLiNER
    entities = extract_entities(full_text)

    # Step 2: Generate embedding using BGE
    embedding = generate_embedding(full_text)

    # Step 3: Build structured result
    result = {
        "email_id": email_id,
        "customer_id": customer_id,
        "sender": sender,
        "subject": subject,
        "body": body,
        "processed_at": datetime.now(timezone.utc).isoformat(),
        "entities": entities,
        "embedding": embedding,
        "embedding_dimensions": len(embedding),
        "processing_status": "completed"
    }

    # Step 4: Persist the result
    with open(EMAIL_STORE, "a", encoding="utf-8") as file:
        file.write(json.dumps(result, ensure_ascii=False) + "\n")

    return result


if __name__ == "__main__":
    sample = process_email(
        email_id="EMAIL_001",
        customer_id="CUSTOMER_001",
        sender="john@example.com",
        subject="Enterprise package pricing",
        body=(
            "Hello, we are interested in your enterprise package. "
            "Please share pricing around $5000 and arrange a demo "
            "within the next 30 days."
        )
    )

    print("\nEmail processed successfully!")
    print("Email ID:", sample["email_id"])
    print("Entities:", sample["entities"])
    print("Embedding dimensions:", sample["embedding_dimensions"])
