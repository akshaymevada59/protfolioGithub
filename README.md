# 🎬 CineMatch: Movie & OTT Recommendation Database System (DBMS)

An end-to-end, high-performance Database Management System (DBMS) project designed to model, manage, and generate personalized movie recommendations across multi-platform Over-The-Top (OTT) streaming providers (such as Netflix, Amazon Prime Video, Disney+, HBO Max, and Hulu).

---

## 🌟 Key DBMS Highlights for Evaluation & Viva

- **Full 3NF / BCNF Normalization**: Rigorously decomposed tables to eliminate insertion, update, and deletion anomalies.
- **Pure SQL Recommendation Engine**:
  - **Content-Based Filtering**: Matches genres with user high-affinity titles ($\ge 4.0$ stars) using Common Table Expressions (CTEs).
  - **Collaborative Filtering**: Discovers peer users with similar taste profiles via self-joins and peer aggregation.
  - **Subscription-Aware Filtering**: Directly queries active user subscriptions (`user_subscriptions`) to surface immediate, paywall-free recommendations.
- **Automated Database Triggers**:
  - `trg_update_avg_rating_insert`, `trg_update_avg_rating_update`, and `trg_update_avg_rating_delete` automatically recompute `movies.avg_rating` within the database engine whenever a review is posted or modified.
- **Database Views**:
  - `vw_movie_catalog`: Flattens many-to-many movie, genre, director, and platform relationships with aggregated strings for fast display.
  - `vw_user_subscription_status`: Real-time view of active platform memberships.
- **Comprehensive Integrity Constraints**:
  - Primary Keys (`AUTOINCREMENT`), Foreign Keys (`ON DELETE CASCADE` / `ON DELETE SET NULL`), Check Constraints (`rating BETWEEN 1 AND 5`, `monthly_price_usd >= 0`), and Unique constraints.
- **Interactive UI Presentation**:
  - Built with Streamlit for a sleek, dark-themed cinematic demo.

---

## 🗄️ Database Architecture & Schema

### Entity-Relationship (ER) Model

```mermaid
erDiagram
    USERS ||--o{ RATINGS_REVIEWS : writes
    USERS ||--o{ WATCH_HISTORY : watches
    USERS ||--o{ USER_SUBSCRIPTIONS : holds
    OTT_PLATFORMS ||--o{ USER_SUBSCRIPTIONS : "subscribed to"
    OTT_PLATFORMS ||--o{ MOVIE_PLATFORMS : streams
    MOVIES ||--o{ MOVIE_PLATFORMS : "available on"
    MOVIES ||--o{ RATINGS_REVIEWS : receives
    MOVIES ||--o{ WATCH_HISTORY : recorded_in
    DIRECTORS ||--o{ MOVIES : directs
    MOVIES ||--o{ MOVIE_GENRES : has
    GENRES ||--o{ MOVIE_GENRES : classifies
```

### Relational Schema Summary:
1. **`directors`** (`director_id` [PK], `name`, `nationality`, `birth_year`)
2. **`genres`** (`genre_id` [PK], `genre_name`)
3. **`movies`** (`movie_id` [PK], `title`, `release_year`, `duration_min`, `director_id` [FK], `age_rating`, `avg_rating`, `poster_url`, `synopsis`)
4. **`movie_genres`** (`movie_id` [PK, FK], `genre_id` [PK, FK]) *(Bridge table for M:N)*
5. **`ott_platforms`** (`platform_id` [PK], `platform_name`, `monthly_price_usd`, `website`)
6. **`movie_platforms`** (`movie_id` [PK, FK], `platform_id` [PK, FK], `is_free_with_sub`, `stream_quality`) *(Bridge table for M:N)*
7. **`users`** (`user_id` [PK], `username`, `email`, `country`, `created_at`)
8. **`user_subscriptions`** (`subscription_id` [PK], `user_id` [FK], `platform_id` [FK], `start_date`, `end_date`, `is_active`)
9. **`ratings_reviews`** (`review_id` [PK], `user_id` [FK], `movie_id` [FK], `rating`, `review_text`, `created_at`)
10. **`watch_history`** (`watch_id` [PK], `user_id` [FK], `movie_id` [FK], `watched_at`, `watched_duration_min`, `completed`)

---

## 🚀 How to Run the Project

### Option 1: Quick Launch (Windows)
Double click `run_project.bat` in this folder.

### Option 2: From Terminal
```powershell
# 1. (Optional) Initialize / Reset the Database
python db_manager.py

# 2. Launch the Streamlit Web Application
python -m streamlit run app.py
```
The browser will automatically open at `http://localhost:8501`.

---

## 🎯 Recommendation Queries Breakdown

### 1. Content-Based Recommendation (Pure SQL)
```sql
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
LIMIT 6;
```

### 2. Collaborative Filtering (Peer Similarity in SQL)
```sql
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
LIMIT 6;
```

---

## 🧹 Normalization Summary

| Normal Form | Problem Solved | Implementation in CineMatch |
| :--- | :--- | :--- |
| **1NF** | Multi-valued attributes (e.g. storing `"Action, Sci-Fi"` or multiple streaming platforms in one cell). | Decomposed into atomic tables `genres`, `ott_platforms` and separate bridge tables `movie_genres`, `movie_platforms`. |
| **2NF** | Partial dependencies where non-key columns depend on only part of a composite primary key. | For `movie_platforms(movie_id, platform_id, stream_quality)`, platform metadata (`platform_name`, `price`) was decoupled into `ott_platforms`. |
| **3NF / BCNF** | Transitive dependencies where non-key attributes depend on another non-key attribute. | Director details (`name`, `nationality`) depend on `director_id` rather than directly on `movie_id`. Decomposed into separate `directors` table. |

---

## 📁 File Structure
- `schema.sql`: Full DDL script with tables, constraints, indexes, triggers, and views.
- `seed_data.sql`: Realistic dataset covering 28 blockbuster movies, 6 OTT platforms, 8 users, subscriptions, ratings, and watch logs.
- `db_manager.py`: Python module managing the SQLite connection, executing SQL queries, and handling recommendations.
- `app.py`: Streamlit-based graphical presentation app.
- `PROJECT_REPORT_AND_VIVA.md`: Comprehensive reference report and viva defense guide.
- `er_diagram_presentation.html` & `er_diagram_presentation.svg`: Poster-ready vector ER diagram.
- `run_project.bat`: One-click execution launcher for Windows.
