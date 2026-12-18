
import torch
from gliner import GLiNER

MODEL_PATH = "./models/gliner"

print("Loading GLiNER...")

model = GLiNER.from_pretrained(
    MODEL_PATH,
    map_location="cpu"
)

model.eval()

ENTITY_LABELS = [
    "person",
    "organization",
    "company",
    "job title",
    "product",
    "competitor",
    "location",
    "date",
    "price",
    "currency",
    "percentage",
    "duration",
    "email address",
    "phone number",
    "business requirement",
    "business problem"
]


def extract_entities(email_text: str):

    with torch.inference_mode():
        entities = model.predict_entities(
            email_text,
            ENTITY_LABELS,
            threshold=0.4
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
    above our budget. We need implementation
    within 30 days.

    Regards,
    John Smith
    CTO
    """

    print(extract_entities(sample))
