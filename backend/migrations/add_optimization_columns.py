"""
Database Migration - Add optimization columns and indexes
Adds video quality URLs, avatar sizes, processing status, and indexes
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "ars_nepal.db")


def migrate_videos_table():
    """Add video optimization columns to videos table"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # New columns for video quality URLs
    new_columns = [
        ("video_url_360p", "TEXT"),
        ("video_url_720p", "TEXT"),
        ("video_url_1080p", "TEXT"),
        ("thumbnail_small_url", "TEXT"),
        ("file_size_bytes", "BIGINT"),
        ("duration_seconds", "FLOAT"),
        ("width", "INTEGER"),
        ("height", "INTEGER"),
        ("processing_status", "TEXT DEFAULT 'pending'"),
        ("processed_at", "TIMESTAMP"),
        ("r2_folder_path", "TEXT"),
    ]

    for col_name, col_type in new_columns:
        try:
            cursor.execute(f"ALTER TABLE videos ADD COLUMN {col_name} {col_type}")
            print(f"Added column: {col_name}")
        except sqlite3.OperationalError as e:
            if "duplicate column name" in str(e).lower():
                print(f"Column already exists: {col_name}")
            else:
                print(f"Error adding {col_name}: {e}")

    # Add indexes
    indexes = [
        ("idx_videos_user_id", "videos", "user_id"),
        ("idx_videos_status", "videos", "status"),
        ("idx_videos_created_at", "videos", "created_at"),
        ("idx_videos_is_trending", "videos", "is_trending"),
        ("idx_videos_is_featured", "videos", "is_featured"),
        ("idx_videos_status_created", "videos", "status, created_at"),
    ]

    for idx_name, table, columns in indexes:
        try:
            cursor.execute(
                f"CREATE INDEX IF NOT EXISTS {idx_name} ON {table} ({columns})"
            )
            print(f"Created index: {idx_name}")
        except sqlite3.OperationalError as e:
            print(f"Error creating index {idx_name}: {e}")

    conn.commit()
    conn.close()
    print("Videos table migration completed!")


def migrate_users_table():
    """Add avatar optimization columns to users table"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # New columns for avatar sizes
    new_columns = [
        ("avatar_small_url", "TEXT"),
        ("avatar_medium_url", "TEXT"),
        ("avatar_large_url", "TEXT"),
        ("cover_url", "TEXT"),
        ("r2_base_path", "TEXT"),
    ]

    for col_name, col_type in new_columns:
        try:
            cursor.execute(f"ALTER TABLE users ADD COLUMN {col_name} {col_type}")
            print(f"Added column: {col_name}")
        except sqlite3.OperationalError as e:
            if "duplicate column name" in str(e).lower():
                print(f"Column already exists: {col_name}")
            else:
                print(f"Error adding {col_name}: {e}")

    # Add indexes
    indexes = [
        ("idx_users_username", "users", "username"),
        ("idx_users_email", "users", "email"),
        ("idx_users_created_at", "users", "created_at"),
        ("idx_users_is_banned", "users", "is_banned"),
        ("idx_users_role", "users", "role"),
    ]

    for idx_name, table, columns in indexes:
        try:
            cursor.execute(
                f"CREATE INDEX IF NOT EXISTS {idx_name} ON {table} ({columns})"
            )
            print(f"Created index: {idx_name}")
        except sqlite3.OperationalError as e:
            print(f"Error creating index {idx_name}: {e}")

    conn.commit()
    conn.close()
    print("Users table migration completed!")


def create_video_views_table():
    """Create video_views table for analytics"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS video_views (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            video_id INTEGER NOT NULL,
            user_id INTEGER,
            ip_address VARCHAR(50),
            country VARCHAR(100),
            device_type VARCHAR(50),
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Add indexes
    indexes = [
        ("idx_video_views_video_id", "video_views", "video_id"),
        ("idx_video_views_user_id", "video_views", "user_id"),
        ("idx_video_views_created_at", "video_views", "created_at"),
    ]

    for idx_name, table, columns in indexes:
        try:
            cursor.execute(
                f"CREATE INDEX IF NOT EXISTS {idx_name} ON {table} ({columns})"
            )
            print(f"Created index: {idx_name}")
        except sqlite3.OperationalError as e:
            print(f"Error creating index {idx_name}: {e}")

    conn.commit()
    conn.close()
    print("Video views table created!")


def create_video_likes_table():
    """Create video_likes table if not exists"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS video_likes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            video_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(video_id, user_id)
        )
    """)

    # Add indexes
    try:
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_video_likes_video_id ON video_likes (video_id)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_video_likes_user_id ON video_likes (user_id)"
        )
        print("Created video_likes indexes")
    except sqlite3.OperationalError as e:
        print(f"Error: {e}")

    conn.commit()
    conn.close()
    print("Video likes table created!")


def create_followers_table():
    """Create followers table if not exists"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS followers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            follower_id INTEGER NOT NULL,
            following_id INTEGER NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(follower_id, following_id)
        )
    """)

    # Add indexes
    try:
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_followers_follower_id ON followers (follower_id)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_followers_following_id ON followers (following_id)"
        )
        print("Created followers indexes")
    except sqlite3.OperationalError as e:
        print(f"Error: {e}")

    conn.commit()
    conn.close()
    print("Followers table created!")


def run_all_migrations():
    """Run all database migrations"""
    print("Starting database migrations...")
    print("=" * 50)

    migrate_videos_table()
    print()
    migrate_users_table()
    print()
    create_video_views_table()
    print()
    create_video_likes_table()
    print()
    create_followers_table()

    print("=" * 50)
    print("All migrations completed!")


if __name__ == "__main__":
    run_all_migrations()
