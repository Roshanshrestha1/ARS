"""
AI Models Routes
API endpoints for managing AI model selection
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt

from config import AI_BASE_URL, AI_API_KEY, AI_MODEL
from utils.formatters import format_response, format_error

ai_bp = Blueprint("ai", __name__)

AVAILABLE_MODELS = [
    {
        "id": "deepseek-v3.2",
        "name": "DeepSeek V3.2",
        "provider": "DeepSeek",
        "description": "Latest DeepSeek model with enhanced reasoning",
    },
    {
        "id": "deepseek-r1",
        "name": "DeepSeek R1",
        "provider": "DeepSeek",
        "description": "DeepSeek reasoning model",
    },
    {
        "id": "gpt-4o",
        "name": "GPT-4o",
        "provider": "OpenAI",
        "description": "OpenAI's latest flagship model",
    },
    {
        "id": "gpt-4o-mini",
        "name": "GPT-4o Mini",
        "provider": "OpenAI",
        "description": "Fast and cost-effective GPT-4o variant",
    },
    {
        "id": "claude-3.5-sonnet",
        "name": "Claude 3.5 Sonnet",
        "provider": "Anthropic",
        "description": "Anthropic's most intelligent model",
    },
    {
        "id": "claude-3-haiku",
        "name": "Claude 3 Haiku",
        "provider": "Anthropic",
        "description": "Fast and compact Claude model",
    },
    {
        "id": "gemini-2.0-flash",
        "name": "Gemini 2.0 Flash",
        "provider": "Google",
        "description": "Google's fast multimodal model",
    },
]


@ai_bp.route("/models", methods=["GET"])
def list_models():
    """List all available AI models"""
    return jsonify(
        {
            "success": True,
            "data": {
                "current_model": AI_MODEL,
                "base_url": AI_BASE_URL,
                "available_models": AVAILABLE_MODELS,
            },
        }
    )


@ai_bp.route("/models/<model_id>", methods=["GET"])
def get_model(model_id):
    """Get specific model info"""
    model = next((m for m in AVAILABLE_MODELS if m["id"] == model_id), None)
    if not model:
        return jsonify({"success": False, "error": "Model not found"}), 404

    return jsonify(
        {
            "success": True,
            "data": {"model": model, "is_current": model["id"] == AI_MODEL},
        }
    )


@ai_bp.route("/models/current", methods=["GET"])
def get_current_model():
    """Get current active model"""
    return jsonify(
        {
            "success": True,
            "data": {
                "model": AI_MODEL,
                "base_url": AI_BASE_URL,
                "api_key_configured": bool(AI_API_KEY),
            },
        }
    )


@ai_bp.route("/models/current", methods=["PUT"])
def set_current_model():
    """Change the active AI model"""
    data = request.get_json()
    model_id = data.get("model_id", "").strip()
    custom_base_url = data.get("base_url", "").strip()

    if not model_id:
        return jsonify({"success": False, "error": "model_id is required"}), 400

    global AI_MODEL, AI_BASE_URL
    AI_MODEL = model_id

    if custom_base_url:
        AI_BASE_URL = custom_base_url

    return jsonify(
        {
            "success": True,
            "data": {
                "model": AI_MODEL,
                "base_url": AI_BASE_URL,
                "message": "Model updated successfully",
            },
        }
    )


@ai_bp.route("/chat", methods=["POST"])
def chat():
    """Chat with AI using the configured model"""
    data = request.get_json()
    message = data.get("message", "")
    system_prompt = data.get("system_prompt", "You are a helpful assistant.")

    if not message:
        return jsonify({"success": False, "error": "message is required"}), 400

    try:
        from openai import OpenAI

        client = OpenAI(base_url=AI_BASE_URL, api_key=AI_API_KEY)

        response = client.chat.completions.create(
            model=AI_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": message},
            ],
        )

        return jsonify(
            {
                "success": True,
                "data": {
                    "response": response.choices[0].message.content,
                    "model": AI_MODEL,
                },
            }
        )
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@ai_bp.route("/models/custom", methods=["POST"])
def add_custom_model():
    """Add a custom model to available models list"""
    data = request.get_json()
    model_id = data.get("model_id", "").strip()
    name = data.get("name", "").strip()
    provider = data.get("provider", "Custom").strip()
    base_url = data.get("base_url", "").strip()
    api_key = data.get("api_key", "").strip()

    if not model_id or not name:
        return jsonify(
            {"success": False, "error": "model_id and name are required"}
        ), 400

    new_model = {
        "id": model_id,
        "name": name,
        "provider": provider,
        "description": f"Custom model: {name}",
        "is_custom": True,
    }
    AVAILABLE_MODELS.append(new_model)

    if base_url:
        global AI_BASE_URL
        AI_BASE_URL = base_url
    if api_key:
        global AI_API_KEY
        AI_API_KEY = api_key

    return jsonify(
        {
            "success": True,
            "data": {"model": new_model, "message": "Custom model added successfully"},
        }
    )
