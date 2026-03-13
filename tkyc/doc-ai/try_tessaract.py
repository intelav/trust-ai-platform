import pytesseract
from PIL import Image, ImageEnhance, ImageFilter
import re

pytesseract.pytesseract.tesseract_cmd = '/usr/bin/tesseract'


def extract_aadhaar_tesseract(image_path):
    # Enhance: Sharpen + contrast
    img = Image.open(image_path).convert('RGB')
    enhancer = ImageEnhance.Contrast(img)
    img = enhancer.enhance(2.0)
    img = img.filter(ImageFilter.SHARPEN)

    config = '--oem 3 --psm 6 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789/,- /'
    text = pytesseract.image_to_string(img, config=config).upper().strip()

    print("TESS TEXT:", repr(text))

    data = {}
    data['AADHAR_NUMBER'] = re.search(r'\b[2-9]\d{11}\b', text).group() if re.search(r'\b[2-9]\d{11}\b', text) else None
    data['DOB'] = re.search(r'\b\d{2}[/-]\d{2}[/-]\d{4}\b', text).group() if re.search(r'\b\d{2}[/-]\d{2}[/-]\d{4}\b',
                                                                                       text) else None
    return data
