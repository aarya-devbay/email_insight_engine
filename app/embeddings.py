
from sentence_transformers import SentenceTransformer
import numpy as np

MODEL_PATH = "./models/bge"

print("Loading BGE model...")

model = SentenceTransformer(
    MODEL_PATH,
    device="cpu"
)


def generate_embedding(email_text: str):

    embedding = model.encode(
        email_text,
        normalize_embeddings=True,
        convert_to_numpy=True
    )

    return embedding.tolist()


def calculate_similarity(email1, email2):

    vec1 = model.encode(
        email1,
        normalize_embeddings=True
    )

    vec2 = model.encode(
        email2,
        normalize_embeddings=True
    )

    return float(np.dot(vec1, vec2))


if __name__ == "__main__":

    email1 = """
    Your enterprise pricing is too expensive
    for our current budget.
    """

    email2 = """
    The proposed package cost exceeds
    what we can currently afford.
    """

    similarity = calculate_similarity(
        email1,
        email2
    )

    print("Similarity:", similarity)

if __name__ == "__main__":
    test_email = """
    Hello, we are interested in your enterprise software.
    Please share your pricing and arrange a product demo.
    """

    embedding = generate_embedding(test_email)

    print("\nBGE loaded successfully!")
    print("Embedding dimensions:", len(embedding))
    print("First 5 values:", embedding[:5])
    