"""
ARS Nepal Admin Panel - Routes Package
Exports all route blueprints
"""

from routes.auth_routes import auth_bp
from routes.user_routes import user_bp
from routes.video_routes import video_bp
from routes.report_routes import report_bp
from routes.notification_routes import notification_bp
from routes.analytics_routes import analytics_bp
from routes.settings_routes import settings_bp

__all__ = [
    "auth_bp",
    "user_bp",
    "video_bp",
    "report_bp",
    "notification_bp",
    "analytics_bp",
    "settings_bp",
]
