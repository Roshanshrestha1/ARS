"""
Hugging Face API Configuration for ARS Nepal
=========================================

Set HUGGINGFACE_API_KEY and HUGGINGFACE_USERNAME environment variables.
See .env.example for configuration.
"""

import os

# Hugging Face Configuration
HUGGINGFACE_API_KEY = os.environ.get("HUGGINGFACE_API_KEY", "")
HUGGINGFACE_USERNAME = os.environ.get("HUGGINGFACE_USERNAME", "aabaramilosuru")
HUGGINGFACE_BASE_URL = "https://huggingface.co"

# Common inference endpoints
INFERENCE_ENDPOINTS = {
    # Text Generation
    "text_generation": f"https://api-inference.huggingface.co/models/{HUGGINGFACE_USERNAME}/gpt2",
    "chat_completion": f"https://api-inference.huggingface.co/models/{HUGGINGFACE_USERNAME}/chatbot",
    # Image Classification
    "image_classification": f"https://api-inference.huggingface.co/models/{HUGGINGFACE_USERNAME}/image-classifier",
    # Speech Recognition
    "speech_recognition": f"https://api-inference.huggingface.co/models/{HUGGINGFACE_USERNAME}/whisper",
    # Translation
    "translation": f"https://api-inference.huggingface.co/models/{HUGGINGFACE_USERNAME}/translation",
    # Sentiment Analysis
    "sentiment": f"https://api-inference.huggingface.co/models/{HUGGINGFACE_USERNAME}/sentiment-analyzer",
}

# Headers for Hugging Face API
HF_HEADERS = {
    "Authorization": f"Bearer {HUGGINGFACE_API_KEY}",
    "Content-Type": "application/json",
}


def get_inference_url(model_type: str) -> str:
    """Get inference URL for specific model type"""
    return INFERENCE_ENDPOINTS.get(model_type, INFERENCE_ENDPOINTS["text_generation"])


def query_huggingface(model_type: str, payload: dict) -> dict:
    """Query Hugging Face inference API"""
    import requests

    url = get_inference_url(model_type)

    try:
        response = requests.post(url, headers=HF_HEADERS, json=payload)
        return response.json()
    except Exception as e:
        return {"error": str(e)}


# Example usage:
# from utils.huggingface import query_huggingface
#
# # Text generation
# result = query_huggingface("text_generation", {
#     "inputs": "Hello, how are you?",
#     "parameters": {"max_new_tokens": 100}
# })
#
# # Sentiment analysis
# result = query_huggingface("sentiment", {
#     "inputs": "I love this app!"
# })
