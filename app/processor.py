
import json
import os
from datetime import datetime, timezone

from app.preprocessing import preprocess_email
from app.extractor import extract_entities
from app.structured_extractor import (
    extract_structured_entities,
    combine_entities
)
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
    """Process an email using preprocessing, GLiNER, regex and BGE."""

    # 1. Validate input
    if not body or not body.strip():
        raise ValueError("Email body cannot be empty")

    if not email_id or not email_id.strip():
        raise ValueError("Email ID cannot be empty")

    if not customer_id or not customer_id.strip():
        raise ValueError("Customer ID cannot be empty")

    # 2. Preprocess email
    processed_email = preprocess_email(
        subject=subject,
        body=body
    )

    clean_subject = processed_email["subject"]
    clean_body = processed_email["body"]
    full_text = processed_email["full_text"]

    if not full_text.strip():
        raise ValueError("No usable text after preprocessing")

    # 3. GLiNER extraction
    gliner_entities = extract_entities(full_text)

    # 4. Regex extraction
    regex_entities = extract_structured_entities(full_text)

    # 5. Combine both extraction results
    final_entities = combine_entities(
        gliner_entities,
        regex_entities
    )

    # 6. Generate BGE embedding
    embedding = generate_embedding(full_text)

    # 7. Build result
    result = {
        "email_id": email_id,
        "customer_id": customer_id,
        "sender": sender,
        "subject": subject,
        "body": body,

        "clean_subject": clean_subject,
        "clean_body": clean_body,
        "processed_text": full_text,

        "entities": final_entities,

        "gliner_entity_count": len(gliner_entities),
        "regex_entity_count": len(regex_entities),
        "final_entity_count": len(final_entities),

        "embedding": embedding,
        "embedding_dimensions": len(embedding),

        "processed_at": datetime.now(timezone.utc).isoformat(),
        "processing_status": "completed"
    }

    # 8. Save result
    os.makedirs(DATA_DIR, exist_ok=True)

    with open(EMAIL_STORE, "a", encoding="utf-8") as file:
        file.write(json.dumps(result, ensure_ascii=False) + "\n")

    return result


if __name__ == "__main__":

    sample = process_email(
        email_id="EMAIL_PREPROCESS_002",
        customer_id="CUSTOMER_001",
        sender="john@example.com",
        subject="Enterprise package pricing",
        body=(
            "Hello, we are interested in your enterprise package. "
            "Please share pricing around $5000 and arrange a demo "
            "within the next 30 days. "
            "You can contact me at john.smith@infotech.com "
            "or +1 415-555-2671. "
            "We may also consider a 15% discount."
        )
    )

    print("\nEmail processed successfully!")

    print("\nCleaned email:")
    print(sample["processed_text"])

    print("\nFinal extracted entities:")

    for entity in sample["entities"]:
        print(
            f"{entity['text']} | "
            f"{entity['label']} | "
            f"{entity['source']}"
        )

    print("\nExtraction statistics:")
    print("GLiNER entities:", sample["gliner_entity_count"])
    print("Regex entities:", sample["regex_entity_count"])
    print("Final entities:", sample["final_entity_count"])

    print("\nEmbedding dimensions:", sample["embedding_dimensions"])
    print("Processing status:", sample["processing_status"])
