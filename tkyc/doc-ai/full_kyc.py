import vertexai
from vertexai.generative_models import GenerativeModel, Part
import os

# Configuration
PROJECT_ID = "verillm-prod"
LOCATION = "asia-south1"  # Mumbai

vertexai.init(project=PROJECT_ID, location=LOCATION)


def perform_full_kyc(id_image_path, selfie_image_path):
    # We use Gemini 2.5 Flash for multimodal reasoning
    model = GenerativeModel("gemini-2.5-flash")

    # Load the two images
    with open(id_image_path, "rb") as f:
        id_part = Part.from_data(data=f.read(), mime_type="image/png")

    with open(selfie_image_path, "rb") as f:
        selfie_part = Part.from_data(data=f.read(), mime_type="image/png")

    # The Prompt for Face Matching + Liveness
    prompt = """
    You are a Fraud Detection Agent. I am providing an ID card and a live selfie.

    TASK 1: Extract ID details (Name, ID Number).
    TASK 2: Compare the face on the ID card with the face in the selfie. 
    TASK 3: Perform a liveness check on the ID card. 

    Return JSON:
    {
      "id_details": {...},
      "face_match": {
          "score": 0.0 to 1.0,
          "is_same_person": boolean,
          "reasoning": "Explain why they match or don't"
      },
      "liveness_check": {
          "is_original_document": boolean,
          "fraud_flags": ["screen_reflection", "pixelation", "printed_photo_detected"]
      }
    }
    """

    response = model.generate_content([id_part, selfie_part, prompt])
    print(response.text)


if __name__ == "__main__":
    perform_full_kyc("../images/atul_pan.png", "../images/pan2.jpg")