from transformers import LayoutLMv3Processor, LayoutLMv3ForTokenClassification
from PIL import Image
import torch

processor = LayoutLMv3Processor.from_pretrained("microsoft/layoutlmv3-base")
model = LayoutLMv3ForTokenClassification.from_pretrained("microsoft/layoutlmv3-base")

image = Image.open("../images/atul_aadhar.png").convert("RGB")

encoding = processor(image, return_tensors="pt")
outputs = model(**encoding)

logits = outputs.logits
predictions = torch.argmax(logits, dim=2)

print(predictions)
