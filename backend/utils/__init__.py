"""
ARS Nepal Admin Panel - Utils Package
Utility modules for JWT, formatters, and helpers
"""

from utils.jwt_helper import (
    setup_jwt_helper,
    generate_tokens,
    decode_token_with_validation,
    get_token_claims,
    get_token_identity,
    get_user_info_from_token,
    refresh_access_token,
    TokenManager,
)

from utils.formatters import (
    format_response,
    format_error,
    format_pagination,
    format_date,
    parse_date,
    format_number,
    format_file_size,
    format_duration,
    format_percentage,
    sanitize_string,
    truncate_words,
    format_time_ago,
    format_list,
    parse_json,
    to_json,
    clean_dict,
    flatten_dict,
    chunk_list,
    deduplicate_list,
    ResponseFormatter,
)

__all__ = [
    # JWT helpers
    "setup_jwt_helper",
    "generate_tokens",
    "decode_token_with_validation",
    "get_token_claims",
    "get_token_identity",
    "get_user_info_from_token",
    "refresh_access_token",
    "TokenManager",
    # Formatters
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
