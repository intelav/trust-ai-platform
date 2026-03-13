# Trust AI Platform

AI-driven Tokenized KYC platform combined with cryptographically verifiable LLM responses.

This repository demonstrates how identity verification systems and AI inference systems can be combined into a **trust-first architecture**.

## Architecture
![Tokenized KYC Architecture](architecture/tokenized_kyc_architecture.png)

## Components

### Tokenized KYC Agent
AI-powered identity verification prototype using multimodal models.

Capabilities:
- ID document extraction
- Face comparison
- Fraud signal detection
- Liveness reasoning
- Structured verification output

### VeriLLM Proxy
A cryptographic proxy that verifies AI responses.

Features:
- Response hashing
- Session signatures
- Replay protection
- Audit trail

## Architecture

See the architecture diagram inside the `architecture/` folder.

## Example KYC Output
{
  "id_details": {
    "name": "ATUL VAISH",
    "id_number": "ADEPV3668C"
  },
  "face_match": {
    "score": 0.03,
    "is_same_person": false,
    "reasoning": "The face on the ID card is a male, while the face in the selfie is a female. 
     These are clearly two distinct individuals with different gender, age, and facial features.
     There is no match between the person in the selfie and the person on the ID card."
  },
  "liveness_check": {
    "is_original_document": true,
    "fraud_flags": []
  }
}

## Technologies

- Python
- FastAPI
- Google Vertex AI
- Gemini Multimodal Models
- Cryptographic Signing

## Author

Atul Vaish  
https://github.com/intelav
