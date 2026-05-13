"""
ARS Nepal Admin Panel - Formatters
Response formatting and utility functions
"""

from flask import jsonify
from datetime import datetime
import json


def format_response(data, status_code=200):
    """Format successful response"""
    return jsonify({"success": True, "data": data}), status_code


def format_error(message, status_code=400, error_code=None):
    """Format error response"""
    response = {"success": False, "error": message}

    if error_code:
        response["error_code"] = error_code

    return jsonify(response), status_code


def format_pagination(items, total, page, per_page):
    """Format paginated response"""
    return {
        "items": items,
        "pagination": {
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": (total + per_page - 1) // per_page if per_page > 0 else 0,
            "has_next": page * per_page < total,
            "has_prev": page > 1,
        },
    }


def format_date(date, format_string="%Y-%m-%d %H:%M:%S"):
    """Format date to string"""
    if isinstance(date, datetime):
        return date.strftime(format_string)
    elif isinstance(date, str):
        return date
    return None


def parse_date(date_string):
    """Parse date string to datetime"""
    if isinstance(date_string, datetime):
        return date_string

    formats = [
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d",
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%dT%H:%M:%S.%fZ",
    ]

    for fmt in formats:
        try:
            return datetime.strptime(date_string, fmt)
        except (ValueError, TypeError):
            continue

    return None


def format_number(number, abbreviation=False):
    """Format number with abbreviations"""
    if abbreviation:
        if number >= 1000000:
            return f"{number / 1000000:.1f}M"
        elif number >= 1000:
            return f"{number / 1000:.1f}K"
    return str(number)


def format_file_size(bytes_size):
    """Format file size in human readable format"""
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if bytes_size < 1024.0:
            return f"{bytes_size:.1f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.1f} PB"


def format_duration(seconds):
    """Format duration in seconds to readable format"""
    if seconds < 60:
        return f"{seconds}s"
    elif seconds < 3600:
        minutes = seconds // 60
        secs = seconds % 60
        return f"{minutes}m {secs}s"
    else:
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        return f"{hours}h {minutes}m"


def format_percentage(value, total, decimals=1):
    """Format percentage"""
    if total == 0:
        return "0%"
    return f"{(value / total * 100):.{decimals}f}%"


def sanitize_string(text, max_length=None):
    """Sanitize string for display"""
    if not text:
        return ""

    # Remove HTML tags
    import re

    text = re.sub(r"<[^>]+>", "", text)

    # Trim whitespace
    text = " ".join(text.split())

    # Truncate if needed
    if max_length and len(text) > max_length:
        text = text[: max_length - 3] + "..."

    return text


def truncate_words(text, word_count):
    """Truncate text to word count"""
    words = text.split()
    if len(words) <= word_count:
        return text
    return " ".join(words[:word_count]) + "..."


def format_time_ago(date):
    """Format date as 'time ago' string"""
    if isinstance(date, str):
        date = parse_date(date)

    if not date:
        return "Unknown"

    now = datetime.utcnow()
    diff = now - date

    seconds = diff.total_seconds()

    if seconds < 60:
        return "Just now"
    elif seconds < 3600:
        minutes = int(seconds / 60)
        return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
    elif seconds < 86400:
        hours = int(seconds / 3600)
        return f"{hours} hour{'s' if hours != 1 else ''} ago"
    elif seconds < 604800:
        days = int(seconds / 86400)
        return f"{days} day{'s' if days != 1 else ''} ago"
    elif seconds < 2592000:
        weeks = int(seconds / 604800)
        return f"{weeks} week{'s' if weeks != 1 else ''} ago"
    elif seconds < 31536000:
        months = int(seconds / 2592000)
        return f"{months} month{'s' if months != 1 else ''} ago"
    else:
        years = int(seconds / 31536000)
        return f"{years} year{'s' if years != 1 else ''} ago"


def format_list(items, separator=", "):
    """Format list to string"""
    if not items:
        return ""
    return separator.join(str(item) for item in items)


def parse_json(json_string, default=None):
    """Parse JSON string safely"""
    try:
        return json.loads(json_string)
    except (json.JSONDecodeError, TypeError):
        return default


def to_json(data):
    """Convert data to JSON string"""
    return json.dumps(data)


def clean_dict(data):
    """Clean dictionary by removing None values"""
    if not isinstance(data, dict):
        return data

    return {k: v for k, v in data.items() if v is not None}


def flatten_dict(data, parent_key="", separator="_"):
    """Flatten nested dictionary"""
    items = []
    for key, value in data.items():
        new_key = f"{parent_key}{separator}{key}" if parent_key else key
        if isinstance(value, dict):
            items.extend(flatten_dict(value, new_key, separator).items())
        else:
            items.append((new_key, value))
    return dict(items)


def chunk_list(items, chunk_size):
    """Split list into chunks"""
    return [items[i : i + chunk_size] for i in range(0, len(items), chunk_size)]


def deduplicate_list(items):
    """Remove duplicates from list while preserving order"""
    seen = set()
    result = []
    for item in items:
        if item not in seen:
            seen.add(item)
            result.append(item)
    return result


class ResponseFormatter:
    """Response formatter class"""

    @staticmethod
    def success(data, message=None):
        """Format success response"""
        response = {"success": True}
        if data is not None:
            response["data"] = data
        if message:
            response["message"] = message
        return jsonify(response), 200

    @staticmethod
    def error(message, code=400, details=None):
        """Format error response"""
        response = {"success": False, "error": message}
        if details:
            response["details"] = details
        return jsonify(response), code

    @staticmethod
    def paginated(items, total, page, per_page):
        """Format paginated response"""
        return ResponseFormatter.success(
            format_pagination(items, total, page, per_page)
        )

    @staticmethod
    def created(data, message="Created successfully"):
        """Format created response"""
        return ResponseFormatter.success(data, message)

    @staticmethod
    def updated(data, message="Updated successfully"):
        """Format updated response"""
        return ResponseFormatter.success(data, message)

    @staticmethod
    def deleted(message="Deleted successfully"):
        """Format deleted response"""
        return ResponseFormatter.success({"message": message})

    @staticmethod
    def not_found(resource="Resource"):
        """Format not found response"""
        return ResponseFormatter.error(f"{resource} not found", 404)

    @staticmethod
    def forbidden(message="Access denied"):
        """Format forbidden response"""
        return ResponseFormatter.error(message, 403)

    @staticmethod
    def unauthorized(message="Authentication required"):
        """Format unauthorized response"""
        return ResponseFormatter.error(message, 401)


# Export
__all__ = [
    "format_response",
    "format_error",
    "format_pagination",
    "format_date",
    "parse_date",
    "format_number",
    "format_file_size",
    "format_duration",
    "format_percentage",
    "sanitize_string",
    "truncate_words",
    "format_time_ago",
    "format_list",
    "parse_json",
    "to_json",
    "clean_dict",
    "flatten_dict",
    "chunk_list",
    "deduplicate_list",
    "ResponseFormatter",
]
