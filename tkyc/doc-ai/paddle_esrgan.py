from paddleocr import PaddleOCR
import re
import pytesseract
from PIL import Image, ImageEnhance, ImageFilter
import re
import cv2
import os
import numpy as np

pytesseract.pytesseract.tesseract_cmd = '/usr/bin/tesseract'

# Fixed params (2026 version)
# ocr = PaddleOCR(use_textline_orientation=True, lang='en', det_db_thresh=0.3)
#
#
# def extract_aadhaar_paddle(image_path):
#     result = ocr.ocr(image_path, cls=True)
#
#     texts = []
#     for page in result:
#         if page:
#             for line in page:
#                 texts.append(line[1][0][0].upper())
#
#     full_text = ' '.join(texts)
#     print("PADDLE TEXT:", full_text[:400])
#
#     data = {}
#
#     # Aadhaar#
#     aadhaar_match = re.search(r'\b[2-9]\d{11}\b|\b\d{4}\s+\d{4}\s+\d{4}\b', full_text)
#     data['AADHAR_NUMBER'] = aadhaar_match.group().replace(' ', '') if aadhaar_match else None
#
#     # DOB
#     dob_match = re.search(r'\b\d{2}[/-]\d{2}[/-]\d{4}\b', full_text)
#     data['DOB'] = dob_match.group() if dob_match else None
#
#     # Name (smart exclusion)
#     excludes = ['GOVERNMENT', 'INDIA', 'UIDAI', 'AUTHORITY']
#     lines = [l.strip() for l in full_text.split() if len(l.strip()) > 3]
#     for line in lines[:15]:  # Top section
#         words = line.split()
#         if (2 <= len(words) <= 5 and
#                 not any(ex in ' '.join(words) for ex in excludes) and
#                 any(c.isalpha() for c in line)):
#             data['NAME'] = ' '.join(words)
#             break
#
#     # Address (longest post-name or city keywords)
#     cities = ['BENGALURU', 'KARNATAKA', 'BANGALORE']
#     for line in lines:
#         if any(city in line for city in cities) or (len(line) > 20 and '/' in line):
#             data['ADDRESS'] = line
#             break
#
#     return data
#

def enhance_image(image_path):
    """Heavy preprocessing for blurry Aadhaar PNG"""
    img = cv2.imread(image_path)

    # Grayscale + denoise
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    denoised = cv2.fastNlMeansDenoising(gray)

    # Sharpen + contrast
    kernel = np.array([0, -1, 0, -1, 5, -1, 0, -1, 0]).reshape(3, 3)
    sharpened = cv2.filter2D(denoised, -1, kernel)
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(sharpened)

    # Threshold for OCR
    thresh = cv2.adaptiveThreshold(enhanced, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)

    temp_path = 'enhanced_aadhar.jpg'
    cv2.imwrite(temp_path, thresh)
    return temp_path


def enhance_image(image_path):
    """Heavy preprocessing for blurry Aadhaar PNG"""
    img = cv2.imread(image_path)

    # Grayscale + denoise
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    denoised = cv2.fastNlMeansDenoising(gray)

    # Sharpen + contrast
    kernel = np.array([0, -1, 0, -1, 5, -1, 0, -1, 0]).reshape(3, 3)
    sharpened = cv2.filter2D(denoised, -1, kernel)
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(sharpened)

    # Threshold for OCR
    thresh = cv2.adaptiveThreshold(enhanced, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)

    temp_path = 'enhanced_aadhar.jpg'
    cv2.imwrite(temp_path, thresh)
    return temp_path


def extract_aadhaar_tesseract(image_path):
    enhanced_path = enhance_image(image_path)

    # Tesseract ID config
    config = r'--oem 3 --psm 6 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789/,- '
    text = pytesseract.image_to_string(enhanced_path, config=config).upper()

    print("ENHANCED TESS TEXT:", repr(text[:500]))

    data = {}

    # Aadhaar# (from your raw debug)
    aadhaar_matches = re.findall(r'\b\d{4}\s*\d{4}\s*\d{4}\b|\b[2-9]\d{11}\b', text)
    if aadhaar_matches:
        data['AADHAR_NUMBER'] = re.sub(r'\s+', '', aadhaar_matches[0])

    # DOB
    dob_match = re.search(r'\b\d{2}[/-]\d{2}[/-]\d{4}\b', text)
    data['DOB'] = dob_match.group() if dob_match else None

    # Name fallback: longest alphabetic chunk
    alpha_chunks = re.findall(r'[A-Z]{4,}[A-Z\s]{4,20}', text)
    data['NAME'] = alpha_chunks[0].strip() if alpha_chunks else None

    os.remove('enhanced_aadhar.jpg')
    return data


result = extract_aadhaar_tesseract("../images/atul_aadhar.png")
print(result)
