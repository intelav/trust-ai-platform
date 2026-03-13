import easyocr
import re
from PIL import Image
import torch  # optional, for GPU

# Init reader (GPU if available)
reader = easyocr.Reader(['en'], gpu=torch.cuda.is_available())


def extract_aadhaar(image_path):
    image = Image.open(image_path)
    results = reader.readtext(image_path)

    full_text = ' '.join([text for _, text, _ in results]).upper()
    print(full_text)
    data = {}

    # Aadhaar Number: 12 digits, often with spaces
    aadhaar_match = re.search(r'\b\d{4}\s?\d{4}\s?\d{4}\b|\b\d{12}\b', full_text)
    data['AADHAR_NUMBER'] = aadhaar_match.group().replace(' ', '') if aadhaar_match else None

    # Name: Usually after "NAME" or large text block before DOB
    name_match = re.search(r'NAME[:\s]*([A-Z\s]{3,30})', full_text) or \
                 re.search(r'^([A-Z\s]{5,25})(?=\s*(?:DOB|Birth|Date))', full_text, re.MULTILINE)
    data['NAME'] = name_match.group(1).strip() if name_match else None

    # DOB: DD/MM/YYYY or DD-MM-YYYY
    dob_match = re.search(r'(?:DOB|Birth|Date\s*of\s*Birth)[:\s]*(\d{2}[/-]\d{2}[/-]\d{4})', full_text)
    data['DOB'] = dob_match.group(1) if dob_match else None

    # Address: Multi-line after "Address" or large text block
    addr_match = re.search(r'(?:Address|Addr)[:\s]*([A-Z0-9/\s.,]{20,150})', full_text, re.DOTALL)
    data['ADDRESS'] = addr_match.group(1).strip() if addr_match else None

    return data


# Usage
result = extract_aadhaar("../images/atul_aadhar.png")
print(result)
# {'AADHAR_NUMBER': '123456789012', 'NAME': 'JOHN DOE', 'DOB': '01/01/1990', 'ADDRESS': '123 MAIN ST BENGALURU'}
