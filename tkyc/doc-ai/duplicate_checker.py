import vertexai
from vertexai.vision_models import MultiModalEmbeddingModel, Image
import numpy as np

# Configuration
PROJECT_ID = "verillm-prod"
LOCATION = "asia-south1"  # Mumbai

vertexai.init(project=PROJECT_ID, location=LOCATION)


def get_face_embedding(image_path):
    """Converts a face image into a 1408-dimensional vector."""
    model = MultiModalEmbeddingModel.from_pretrained("multimodalembedding@001")

    image = Image.load_from_file(image_path)

    # Generate embeddings
    embeddings = model.get_embeddings(
        image=image,
        dimension=1408  # Standard dimension for this model
    )

    return embeddings.image_embedding


def calculate_similarity(embedding1, embedding2):
    """Calculates how similar two faces are (1.0 is identical)."""
    # Use Cosine Similarity
    dot_product = np.dot(embedding1, embedding2)
    norm1 = np.linalg.norm(embedding1)
    norm2 = np.linalg.norm(embedding2)

    return dot_product / (norm1 * norm2)


if __name__ == "__main__":
    # 1. New user signs up
    new_user_vector = get_face_embedding("../images/atul_selfie.png")

    # 2. Suppose these are vectors already stored in your Database (SQLite/PGVector)
    existing_user_vector = get_face_embedding("../images/old_profile_pic.png")

    # 3. Check for duplicates
    similarity = calculate_similarity(new_user_vector, existing_user_vector)

    print(f"Similarity Score: {similarity:.4f}")

    if similarity > 0.85:  # Threshold for 'Same Person'
        print("ALERT: Duplicate account detected! This person already has an account.")
    else:
        print("No duplicate found. Proceed with onboarding.")