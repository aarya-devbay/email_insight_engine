
import torch
from gliner import GLiNER

MODEL_PATH = "./models/gliner"

print("Loading GLiNER...")

model = GLiNER.from_pretrained(
    MODEL_PATH,
    map_location="cpu"
)

model.eval()

# Keep labels distinct and focused on extractable information.
ENTITY_LABELS = [
    "person",
    "organization",
    "job title",
    "software product",
    "software platform",
    "location",
    "date",
    "monetary amount",
    "percentage",
    "duration",
    "email address",
    "phone number",
    "employee count",
    "number of users",
    "feature",
    "software integration",
    "business requirement",
    "business problem"
]

CONFIDENCE_THRESHOLD = 0.55


def extract_entities(email_text: str):

    if not email_text or not email_text.strip():
        return []

    with torch.inference_mode():
        entities = model.predict_entities(
            email_text,
            ENTITY_LABELS,
            threshold=CONFIDENCE_THRESHOLD
        )

    results = []

    for entity in entities:
        results.append({
            "text": entity["text"],
            "label": entity["label"],
            "start": entity["start"],
            "end": entity["end"],
            "score": float(entity["score"])
        })

    return results


if __name__ == "__main__":

    sample = """
    Hi,

    We are interested in the enterprise package
    from InfoTech Solutions.

    However, the proposed price of $5,000 is
    above our budget. We have approximately
    200 employees and 50 users.

    We need Gmail integration and advanced
    reporting. Implementation must be completed
    within 30 days.

    Regards,
    John Smith
    CTO
    """

    results = extract_entities(sample)

    for entity in results:
        print(entity)
