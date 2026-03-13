from transformers import TrOCRProcessor, VisionEncoderDecoderModel
from PIL import Image
import requests
import torch

# Load model
processor = TrOCRProcessor.from_pretrained("microsoft/trocr-base-printed")
model = VisionEncoderDecoderModel.from_pretrained("microsoft/trocr-base-printed")

# Load image (replace with your PAN image path)
image = Image.open("../images/atul_aadhar.png").convert("RGB")
cropped = image.crop((100, 300, 900, 500))
cropped.save("aadhaar_crop.jpg")
image_cropped = Image.open("aadhaar_crop.jpg").convert("RGB")
# Preprocess
pixel_values = processor(images=image_cropped, return_tensors="pt").pixel_values

# Generate text
generated_ids = model.generate(pixel_values)
generated_text = processor.batch_decode(generated_ids, skip_special_tokens=True)[0]

print("Extracted Text:")
print(generated_text)