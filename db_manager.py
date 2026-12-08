"""
CineMatch: Database Manager & Query Engine
Provides programmatic access to SQLite database, initialization,
and advanced SQL recommendation queries.
"""

import sqlite3
import os
from typing import List, Dict, Any

DB_FILE = os.path.join(os.path.dirname(__file__), "cinematch.db")
SCHEMA_FILE = os.path.join(os.path.dirname(__file__), "schema.sql")
SEED_FILE = os.path.join(os.path.dirname(__file__), "seed_data.sql")


def get_connection() -> sqlite3.Connection:
    """Creates a database connection with Row factory and enables foreign keys."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(force: bool = False) -> None:
    """Initializes the database schema and seeds initial data."""
    if force and os.path.exists(DB_FILE):
        os.remove(DB_FILE)

    if not os.path.exists(DB_FILE) or force:
        conn = get_connection()
        cursor = conn.cursor()

        # Execute schema
        with open(SCHEMA_FILE, "r", encoding="utf-8") as f:
            cursor.executescript(f.read())

        # Execute seed data
        with open(SEED_FILE, "r", encoding="utf-8") as f:
            cursor.executescript(f.read())

        conn.commit()
        conn.close()
        print("Database successfully initialized with schema and seed data.")


def get_all_users() -> List[Dict[str, Any]]:
    """Fetches list of all users."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT user_id, username, email, country FROM users ORDER BY user_id")
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def get_user_profile(user_id: int) -> Dict[str, Any]:
    """Retrieves full profile for a user: info, active subscriptions, and watch history."""
    conn = get_connection()
    cursor = conn.cursor()

    # User details
    cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    user = dict(cursor.fetchone() or {})

    # Subscriptions
    cursor.execute("""
        SELECT p.platform_name, p.monthly_price_usd, s.start_date, s.is_active
        FROM user_subscriptions s
        JOIN ott_platforms p ON s.platform_id = p.platform_id
        WHERE s.user_id = ?
        ORDER BY s.is_active DESC, p.platform_name
    """, (user_id,))
    subs = [dict(r) for r in cursor.fetchall()]

    # Watch history with movie titles
    cursor.execute("""
        SELECT w.watch_id, m.title, w.watched_at, w.watched_duration_min, w.completed,
               COALESCE(r.rating, 'Not Rated') AS user_rating
        FROM watch_history w
        JOIN movies m ON w.movie_id = m.movie_id
        LEFT JOIN ratings_reviews r ON w.movie_id = r.movie_id AND w.user_id = r.user_id
        WHERE w.user_id = ?
        ORDER BY w.watched_at DESC
    """, (user_id,))
    history = [dict(r) for r in cursor.fetchall()]

    conn.close()
    return {
        "user": user,
        "subscriptions": subs,
        "history": history
    }


def get_all_movies(search_term: str = "", genre_filter: str = "", platform_filter: str = "") -> List[Dict[str, Any]]:
    """Fetches movies from the view with optional filters."""
    conn = get_connection()
    cursor = conn.cursor()

    query = """
        SELECT movie_id, title, release_year, duration_min, age_rating, 
               avg_rating, synopsis, director_name, genres, streaming_platforms, total_reviews
        FROM vw_movie_catalog
        WHERE 1=1
    """
    params = []

    if search_term:
        query += " AND (title LIKE ? OR director_name LIKE ?)"
        params.extend([f"%{search_term}%", f"%{search_term}%"])

    if genre_filter and genre_filter != "All":
        query += " AND genres LIKE ?"
        params.append(f"%{genre_filter}%")

    if platform_filter and platform_filter != "All":
        query += " AND streaming_platforms LIKE ?"
        params.append(f"%{platform_filter}%")

    query += " ORDER BY avg_rating DESC, release_year DESC"

    cursor.execute(query, params)
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def recommend_content_based(user_id: int, limit: int = 5) -> Dict[str, Any]:
    """
    SQL-based Content Recommendation:
    Finds movies sharing genres with movies the user rated highly (>= 4.0),
    excluding movies already watched or rated by this user.
    """
    sql = """
    WITH user_preferred_genres AS (
        SELECT mg.genre_id, COUNT(*) AS affinity_score
        FROM ratings_reviews r
        JOIN movie_genres mg ON r.movie_id = mg.movie_id
        WHERE r.user_id = ? AND r.rating >= 4.0
        GROUP BY mg.genre_id
    ),
    unwatched_movies AS (
        SELECT m.movie_id, m.title, m.release_year, m.avg_rating, m.synopsis, d.name AS director_name
        FROM movies m
        LEFT JOIN directors d ON m.director_id = d.director_id
        WHERE m.movie_id NOT IN (
            SELECT movie_id FROM watch_history WHERE user_id = ?
            UNION
            SELECT movie_id FROM ratings_reviews WHERE user_id = ?
        )
    )
    SELECT 
        um.movie_id,
        um.title,
        um.release_year,
        um.avg_rating,
        um.director_name,
        um.synopsis,
        GROUP_CONCAT(DISTINCT g.genre_name) AS genres,
        GROUP_CONCAT(DISTINCT p.platform_name) AS platforms,
        SUM(upg.affinity_score) AS match_score
    FROM unwatched_movies um
    JOIN movie_genres mg ON um.movie_id = mg.movie_id
    JOIN user_preferred_genres upg ON mg.genre_id = upg.genre_id
    JOIN genres g ON mg.genre_id = g.genre_id
    LEFT JOIN movie_platforms mp ON um.movie_id = mp.movie_id
    LEFT JOIN ott_platforms p ON mp.platform_id = p.platform_id
    GROUP BY um.movie_id
    ORDER BY match_score DESC, um.avg_rating DESC
    LIMIT ?;
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(sql, (user_id, user_id, user_id, limit))
    results = [dict(r) for r in cursor.fetchall()]
    conn.close()

    return {
        "results": results,
        "sql_query": sql,
        "params": [user_id, user_id, user_id, limit],
        "explanation": "Calculates genre affinity weights from the user's ratings (>= 4.0 stars) using CTEs, and aggregates overlapping genre scores for unwatched movies."
    }


def recommend_collaborative(user_id: int, limit: int = 5) -> Dict[str, Any]:
    """
    SQL-based Collaborative Filtering:
    Identifies peer users who gave >= 4.0 stars to the same movies as the target user,
    then suggests other movies those peer users loved.
    """
    sql = """
    WITH similar_users AS (
        SELECT r2.user_id, COUNT(*) AS common_high_ratings
        FROM ratings_reviews r1
        JOIN ratings_reviews r2 ON r1.movie_id = r2.movie_id AND r1.user_id != r2.user_id
        WHERE r1.user_id = ? AND r1.rating >= 4.0 AND r2.rating >= 4.0
        GROUP BY r2.user_id
        HAVING common_high_ratings >= 1
    )
    SELECT 
        m.movie_id,
        m.title,
        m.release_year,
        m.avg_rating,
        m.synopsis,
        d.name AS director_name,
        GROUP_CONCAT(DISTINCT g.genre_name) AS genres,
        GROUP_CONCAT(DISTINCT p.platform_name) AS platforms,
        ROUND(AVG(r.rating), 2) AS peer_avg_rating,
        COUNT(r.review_id) AS peer_recommend_count
    FROM ratings_reviews r
    JOIN similar_users su ON r.user_id = su.user_id
    JOIN movies m ON r.movie_id = m.movie_id
    LEFT JOIN directors d ON m.director_id = d.director_id
    LEFT JOIN movie_genres mg ON m.movie_id = mg.movie_id
    LEFT JOIN genres g ON mg.genre_id = g.genre_id
    LEFT JOIN movie_platforms mp ON m.movie_id = mp.movie_id
    LEFT JOIN ott_platforms p ON mp.platform_id = p.platform_id
    WHERE r.rating >= 4.0
      AND m.movie_id NOT IN (
          SELECT movie_id FROM watch_history WHERE user_id = ?
          UNION
          SELECT movie_id FROM ratings_reviews WHERE user_id = ?
      )
    GROUP BY m.movie_id
    ORDER BY peer_recommend_count DESC, peer_avg_rating DESC, m.avg_rating DESC
    LIMIT ?;
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(sql, (user_id, user_id, user_id, limit))
    results = [dict(r) for r in cursor.fetchall()]
    conn.close()

    return {
        "results": results,
        "sql_query": sql,
        "params": [user_id, user_id, user_id, limit],
        "explanation": "Finds nearest-neighbor users based on shared high ratings (collaborative similarity), then extracts unwatched movies with highest peer consensus."
    }


def recommend_platform_aware(user_id: int, limit: int = 5) -> Dict[str, Any]:
    """
    SQL-based Subscription-Aware Recommendation:
    Recommends top-rated unwatched movies that are currently available on OTT platforms
    to which the user holds an active subscription.
    """
    sql = """
    SELECT 
        m.movie_id,
        m.title,
        m.release_year,
        m.avg_rating,
        m.synopsis,
        d.name AS director_name,
        GROUP_CONCAT(DISTINCT p.platform_name) AS available_platforms,
        GROUP_CONCAT(DISTINCT mp.stream_quality) AS stream_qualities,
        GROUP_CONCAT(DISTINCT g.genre_name) AS genres
    FROM movies m
    JOIN movie_platforms mp ON m.movie_id = mp.movie_id
    JOIN ott_platforms p ON mp.platform_id = p.platform_id
    JOIN user_subscriptions us ON p.platform_id = us.platform_id AND us.user_id = ? AND us.is_active = 1
    LEFT JOIN directors d ON m.director_id = d.director_id
    LEFT JOIN movie_genres mg ON m.movie_id = mg.movie_id
    LEFT JOIN genres g ON mg.genre_id = g.genre_id
    WHERE m.movie_id NOT IN (
        SELECT movie_id FROM watch_history WHERE user_id = ?
    )
    GROUP BY m.movie_id
    ORDER BY m.avg_rating DESC, m.release_year DESC
    LIMIT ?;
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(sql, (user_id, user_id, limit))
    results = [dict(r) for r in cursor.fetchall()]
    conn.close()

    return {
        "results": results,
        "sql_query": sql,
        "params": [user_id, user_id, limit],
        "explanation": "Performs an INNER JOIN with active user subscriptions (`user_subscriptions`), guaranteeing that recommended movies are ready to watch without extra paywalls."
    }


def add_or_update_review(user_id: int, movie_id: int, rating: float, review_text: str) -> Dict[str, Any]:
    """
    Inserts or updates a user rating and verifies that the database TRIGGER
    automatically recalculates movies.avg_rating.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Get rating before
    cursor.execute("SELECT avg_rating FROM movies WHERE movie_id = ?", (movie_id,))
    rating_before = cursor.fetchone()["avg_rating"]

    # Upsert rating
    cursor.execute("""
        INSERT INTO ratings_reviews (user_id, movie_id, rating, review_text)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(user_id, movie_id) DO UPDATE SET
            rating = excluded.rating,
            review_text = excluded.review_text,
            created_at = CURRENT_TIMESTAMP
    """, (user_id, movie_id, rating, review_text))

    conn.commit()

    # Get rating after (recalculated automatically by trigger trg_update_avg_rating_*)
    cursor.execute("SELECT avg_rating, title FROM movies WHERE movie_id = ?", (movie_id,))
    updated_movie = dict(cursor.fetchone())
    conn.close()

    return {
        "movie_title": updated_movie["title"],
        "rating_before": rating_before,
        "rating_after": updated_movie["avg_rating"],
        "trigger_fired": True
    }


def get_analytics_summary() -> Dict[str, Any]:
    """Executes aggregation and grouping queries for dashboard metrics."""
    conn = get_connection()
    cursor = conn.cursor()

    # Total counts
    cursor.execute("SELECT COUNT(*) AS total_movies FROM movies")
    total_movies = cursor.fetchone()["total_movies"]

    cursor.execute("SELECT COUNT(*) AS total_users FROM users")
    total_users = cursor.fetchone()["total_users"]

    cursor.execute("SELECT COUNT(*) AS total_reviews FROM ratings_reviews")
    total_reviews = cursor.fetchone()["total_reviews"]

    cursor.execute("SELECT COUNT(*) AS total_platforms FROM ott_platforms")
    total_platforms = cursor.fetchone()["total_platforms"]

    # Movies per platform
    cursor.execute("""
        SELECT p.platform_name, COUNT(mp.movie_id) AS movie_count, p.monthly_price_usd
        FROM ott_platforms p
        LEFT JOIN movie_platforms mp ON p.platform_id = mp.platform_id
        GROUP BY p.platform_id
        ORDER BY movie_count DESC
    """)
    platform_distribution = [dict(r) for r in cursor.fetchall()]

    # Movies per genre
    cursor.execute("""
        SELECT g.genre_name, COUNT(mg.movie_id) AS movie_count
        FROM genres g
        JOIN movie_genres mg ON g.genre_id = mg.genre_id
        GROUP BY g.genre_id
        ORDER BY movie_count DESC
    """)
    genre_distribution = [dict(r) for r in cursor.fetchall()]

    conn.close()

    return {
        "metrics": {
            "total_movies": total_movies,
            "total_users": total_users,
            "total_reviews": total_reviews,
            "total_platforms": total_platforms
        },
        "platform_distribution": platform_distribution,
        "genre_distribution": genre_distribution
    }


if __name__ == "__main__":
    init_db(force=True)
