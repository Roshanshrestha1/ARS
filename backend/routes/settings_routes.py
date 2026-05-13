"""
ARS Nepal Admin Panel - Settings Routes
Settings management endpoints for platform configuration
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from datetime import datetime

from models.settings import Settings, BannedWord, DEFAULT_SETTINGS
from utils.formatters import format_response, format_error
from config.database import db_session

# Create blueprint
settings_bp = Blueprint("settings", __name__)


@settings_bp.route("", methods=["GET"])
@jwt_required()
def get_settings():
    """Get all settings"""
    try:
        claims = get_jwt()
        if claims.get("role") not in ["admin", "super_admin"]:
            return format_error("Admin access required"), 403

        # Get all settings
        settings = db_session.query(Settings).all()

        # Organize by category
        result = {
            "features": {},
            "video": {},
            "moderation": {},
            "security": {},
            "general": {},
        }

        for setting in settings:
            if setting.category in result:
                result[setting.category][setting.key] = setting.get_typed_value()

        # Get banned words
        banned_words = db_session.query(BannedWord).all()

        return format_response(
            {
                "settings": result,
                "banned_words": [word.to_dict() for word in banned_words],
            }
        ), 200

    except Exception as e:
        return format_error(f"Failed to get settings: {str(e)}"), 500


@settings_bp.route("", methods=["PUT"])
@jwt_required()
def update_settings():
    """Update settings"""
    try:
        claims = get_jwt()
        if claims.get("role") not in ["admin", "super_admin"]:
            return format_error("Admin access required"), 403

        data = request.get_json()

        if not data:
            return format_error("Invalid request data"), 400

        admin_id = int(get_jwt_identity())
        updated = []

        for key, value in data.items():
            # Find or create setting
            setting = db_session.query(Settings).filter_by(key=key).first()

            if setting:
                # Convert value to string
                if isinstance(value, bool):
                    str_value = "true" if value else "false"
                elif isinstance(value, (int, float)):
                    str_value = str(value)
                else:
                    str_value = str(value)

                setting.value = str_value
                setting.updated_at = datetime.utcnow()
                setting.updated_by = admin_id

                updated.append(key)

        db_session.commit()

        return format_response(
            {"message": "Settings updated successfully", "updated": updated}
        ), 200

    except Exception as e:
        return format_error(f"Failed to update settings: {str(e)}"), 500


@settings_bp.route("/initialize", methods=["POST"])
@jwt_required()
def initialize_settings():
    """Initialize default settings"""
    try:
        claims = get_jwt()
        if claims.get("role") != "super_admin":
            return format_error("Super admin access required"), 403

        # Create default settings if not exist
        for key, config in DEFAULT_SETTINGS.items():
            existing = db_session.query(Settings).filter_by(key=key).first()

            if not existing:
                setting = Settings(
                    key=key,
                    value=config["value"],
                    value_type=config["value_type"],
                    category=config["category"],
                    description=config["description"],
                    updated_by=int(get_jwt_identity()),
                )
                db_session.add(setting)

        db_session.commit()

        return format_response({"message": "Settings initialized successfully"}), 200

    except Exception as e:
        return format_error(f"Failed to initialize settings: {str(e)}"), 500


@settings_bp.route("/banned-words", methods=["GET"])
@jwt_required()
def get_banned_words():
    """Get all banned words"""
    try:
        category = request.args.get("category")

        query = db_session.query(BannedWord)

        if category:
            query = query.filter(BannedWord.category == category)

        words = query.order_by(BannedWord.category, BannedWord.word).all()

        return format_response(
            {"banned_words": [word.to_dict() for word in words]}
        ), 200

    except Exception as e:
        return format_error(f"Failed to get banned words: {str(e)}"), 500


@settings_bp.route("/banned-words", methods=["POST"])
@jwt_required()
def add_banned_word():
    """Add a banned word"""
    try:
        claims = get_jwt()
        if claims.get("role") not in ["admin", "super_admin"]:
            return format_error("Admin access required"), 403

        data = request.get_json()

        word = data.get("word", "").strip().lower()
        category = data.get("category", "inappropriate")
        severity = data.get("severity", "medium")

        if not word:
            return format_error("Word is required"), 400

        # Check if exists
        existing = db_session.query(BannedWord).filter_by(word=word).first()
        if existing:
            return format_error("Word already exists"), 400

        banned_word = BannedWord(
            word=word,
            category=category,
            severity=severity,
            created_by=int(get_jwt_identity()),
        )

        db_session.add(banned_word)
        db_session.commit()

        return format_response(
            {"message": "Banned word added successfully", "word": banned_word.to_dict()}
        ), 200

    except Exception as e:
        return format_error(f"Failed to add banned word: {str(e)}"), 500


@settings_bp.route("/banned-words/<int:word_id>", methods=["DELETE"])
@jwt_required()
def delete_banned_word(word_id):
    """Delete a banned word"""
    try:
        claims = get_jwt()
        if claims.get("role") not in ["admin", "super_admin"]:
            return format_error("Admin access required"), 403

        word = db_session.query(BannedWord).get(word_id)

        if not word:
            return format_error("Word not found"), 404

        db_session.delete(word)
        db_session.commit()

        return format_response({"message": "Banned word deleted successfully"}), 200

    except Exception as e:
        return format_error(f"Failed to delete banned word: {str(e)}"), 500


@settings_bp.route("/export", methods=["GET"])
@jwt_required()
def export_settings():
    """Export settings"""
    try:
        claims = get_jwt()
        if claims.get("role") not in ["admin", "super_admin"]:
            return format_error("Admin access required"), 403

        settings = db_session.query(Settings).all()
        banned_words = db_session.query(BannedWord).all()

        return format_response(
            {
                "settings": {s.key: s.to_dict() for s in settings},
                "banned_words": [w.to_dict() for w in banned_words],
            }
        ), 200

    except Exception as e:
        return format_error(f"Failed to export settings: {str(e)}"), 500
