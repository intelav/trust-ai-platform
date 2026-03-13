import vertexai
from vertexai.generative_models import (
    GenerativeModel,
    Part,
    FunctionDeclaration,
    Tool,
    Content
)
import os
from tenacity import retry, stop_after_attempt, wait_random_exponential

# --- Configuration ---
PROJECT_ID = "verillm-prod"
LOCATION = "asia-south1"  # Mumbai for DPDP compliance
IMAGE_DIR = "../images"

vertexai.init(project=PROJECT_ID, location=LOCATION)

# --- 1. Tool Definition ---
verify_pan_declaration = FunctionDeclaration(
    name="verify_pan_with_government_database",
    description="Verifies a PAN card status with the Income Tax Department database.",
    parameters={
        "type": "object",
        "properties": {
            "pan_number": {"type": "string", "description": "The 10-digit PAN number"},
            "full_name": {"type": "string", "description": "Full name on the card"}
        },
        "required": ["pan_number", "full_name"]
    },
)

id_verification_tool = Tool(function_declarations=[verify_pan_declaration])


# --- 2. Actual Logic for the Tool ---
def verify_pan_with_government_database(pan_number, full_name):
    """Mock function for government API call."""
    print(f"\n[AGENT] Executing Tool: Verifying PAN {pan_number} for {full_name}...")
    # In production, replace this with your actual API request (NSDL/Protean/Aggregator)
    return {
        "status": "VALID",
        "name_match": True,
        "is_active": True,
        "category": "Individual",
        "verified_at": "2026-02-23"
    }


# --- 3. Robust API Calling ---
@retry(wait=wait_random_exponential(min=1, max=60), stop=stop_after_attempt(5))
def run_chat_turn(chat_session, message):
    return chat_session.send_message(message)


def extract_id_data(image_filename):
    # Initialize Model with System Instruction and Tools
    model = GenerativeModel(
        "gemini-2.5-flash",
        tools=[id_verification_tool],
        system_instruction=(
            "You are a professional KYC compliance agent. You extract data with 100% accuracy. "
            "If you detect a PAN card, you MUST call the verification tool before finalizing the JSON."
        )
    )

    # Resolve image path
    image_path = os.path.join(IMAGE_DIR, image_filename)
    if not os.path.exists(image_path):
        print(f"Error: File {image_path} not found.")
        return

    with open(image_path, "rb") as f:
        image_bytes = f.read()

    mime_type = "image/png" if image_filename.lower().endswith(".png") else "image/jpeg"
    image_part = Part.from_data(data=image_bytes, mime_type=mime_type)

    prompt = """
    Analyze this ID card.
    1. Identify if it is Aadhaar or PAN.
    2. Extract data into this JSON format:
    {
      "card_type": "AADHAAR" | "PAN",
      "name": {"value": "str", "confidence": 0.0},
      "id_number": {"value": "str (Mask 8 digits for Aadhaar)", "confidence": 0.0},
      "dob": {"value": "DD/MM/YYYY", "confidence": 0.0},
      "father_name": "str",
      "verification_status": "object from tool if applicable",
      "aadhaar_specific": { "address": "str", "gender": "str", "pincode": "str" },
      "pan_specific": { "is_individual": boolean },
      "flags": ["is_blurry", "is_cropped", "potential_tamper"]
    }
    """

    try:
        chat = model.start_chat()

        # Turn 1: AI analyzes image and decides whether to call tool
        response = run_chat_turn(chat, [image_part, prompt])

        # Check for Function Call
        part = response.candidates[0].content.parts[0]

        if part.function_call:
            call = part.function_call
            if call.name == "verify_pan_with_government_database":
                # Execute Python function
                result = verify_pan_with_government_database(
                    pan_number=call.args["pan_number"],
                    full_name=call.args["full_name"]
                )

                # Turn 2: Provide tool result back to AI to get final JSON
                response = run_chat_turn(chat, Part.from_function_response(
                    name=call.name,
                    response={"content": result}
                ))

        print(f"\n--- Result for {image_filename} ---")
        print(response.text)

    except Exception as e:
        print(f"Failed to process {image_filename}: {e}")


if __name__ == "__main__":
    # Test with your files
    extract_id_data("../images/atul_pan.png")
    # extract_id_data("atul_pan.png")