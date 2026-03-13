import vertexai
from vertexai.generative_models import GenerativeModel, Part
import os
from tenacity import retry, stop_after_attempt, wait_random_exponential
from vertexai.generative_models import FunctionDeclaration, Tool, GenerativeModel

# Configuration
PROJECT_ID = "verillm-prod"
LOCATION = "asia-south1"  # Mumbai for DPDP compliance

vertexai.init(project=PROJECT_ID, location=LOCATION)


# This decorator will automatically retry if the API hits a rate limit
@retry(wait=wait_random_exponential(min=1, max=60), stop=stop_after_attempt(5))
def safe_generate_content(model, contents):
    return model.generate_content(contents)


def extract_id_data(image_filename):
    model = GenerativeModel(
        "gemini-2.5-flash",
        system_instruction="You are a professional KYC compliance agent. You extract data with 100% accuracy and "
                           "never hallucinate. You only output valid JSON."
    )

    # Path setup based on your directory layout
    image_path = os.path.join("../images", image_filename)

    with open(image_path, "rb") as f:
        image_bytes = f.read()

    # Detect mime type based on extension
    mime_type = "image/png" if image_filename.endswith(".png") else "image/jpeg"
    image_part = Part.from_data(data=image_bytes, mime_type=mime_type)

    # Agentic Prompt: Classify first, then extract
    prompt = """
    Analyze this Indian ID card. 
    1. Identify if it is an Aadhaar Card or a PAN Card.
    2. Extract data into this JSON format:
    {
      "card_type": "AADHAAR" | "PAN",
      "name": {"value": "str", "confidence": 0-1.0},
      "id_number": {"Mask first 8 digits for Aadhaar, show full for PAN","confidence": 0-1.0}
      "dob": {"DD/MM/YYYY",confidence": 0-1.0"}
      "father_name": "",
      "aadhaar_specific": {
          "address": "",
          "gender": "",
          "pincode": ""
      },
      "pan_specific": {
          "is_individual": boolean
      },
      "flags": ["is_blurry", "is_cropped", "potential_tamper"]
    }
    If a field is unclear, set confidence to low and describe the issue in 'flags'.
    If a field is not present on the card, leave it as null.
    """

    try:
        # Using the retrying function instead of direct call
        response = safe_generate_content(model, [image_part, prompt])
        print(response.text)
    except Exception as e:
        print(f"Permanent failure after retries: {e}")
    print(f"\n--- Result for {image_filename} ---")
    # print(response.text)


if __name__ == "__main__":
    # You can now pass either file!
    extract_id_data("../images/atul_aadhar.png")
    # extract_id_data("my_pan_card.jpg") # Just drop your PAN in the images folder
