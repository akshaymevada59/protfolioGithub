-- ============================================================================
-- CineMatch: Movie & OTT Recommendation Database Management System
-- Schema Definition (DDL)
-- Compliant with 3NF / BCNF Normalization Standards
-- ============================================================================

PRAGMA foreign_keys = ON;

-- ----------------------------------------------------------------------------
-- 1. DIRECTORS TABLE
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS directors (
    director_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL UNIQUE,
    nationality VARCHAR(50),
    birth_year INTEGER CHECK (birth_year > 1850 AND birth_year <= 2015)
);

-- ----------------------------------------------------------------------------
-- 2. GENRES TABLE
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS genres (
    genre_id INTEGER PRIMARY KEY AUTOINCREMENT,
    genre_name VARCHAR(50) NOT NULL UNIQUE
);

-- ----------------------------------------------------------------------------
-- 3. MOVIES TABLE
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS movies (
    movie_id INTEGER PRIMARY KEY AUTOINCREMENT,
    title VARCHAR(150) NOT NULL,
    release_year INTEGER NOT NULL CHECK (release_year >= 1900 AND release_year <= 2030),
    duration_min INTEGER NOT NULL CHECK (duration_min > 0),
    director_id INTEGER,
    age_rating VARCHAR(10) DEFAULT 'PG-13',
    avg_rating REAL DEFAULT 0.0 CHECK (avg_rating >= 0.0 AND avg_rating <= 5.0),
    poster_url VARCHAR(255),
    synopsis TEXT,
    FOREIGN KEY (director_id) REFERENCES directors(director_id) ON DELETE SET NULL
);

-- ----------------------------------------------------------------------------
-- 4. MOVIE_GENRES (Many-to-Many Bridge Table)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS movie_genres (
    movie_id INTEGER NOT NULL,
    genre_id INTEGER NOT NULL,
    PRIMARY KEY (movie_id, genre_id),
    FOREIGN KEY (movie_id) REFERENCES movies(movie_id) ON DELETE CASCADE,
    FOREIGN KEY (genre_id) REFERENCES genres(genre_id) ON DELETE CASCADE
);

-- ----------------------------------------------------------------------------
-- 5. OTT PLATFORMS TABLE
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ott_platforms (
    platform_id INTEGER PRIMARY KEY AUTOINCREMENT,
    platform_name VARCHAR(50) NOT NULL UNIQUE,
    monthly_price_usd REAL NOT NULL CHECK (monthly_price_usd >= 0.0),
    website VARCHAR(100)
);

-- ----------------------------------------------------------------------------
-- 6. MOVIE_PLATFORMS (Many-to-Many Bridge Table with Attributes)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS movie_platforms (
    movie_id INTEGER NOT NULL,
    platform_id INTEGER NOT NULL,
    is_free_with_sub BOOLEAN DEFAULT 1 CHECK (is_free_with_sub IN (0, 1)),
    stream_quality VARCHAR(10) DEFAULT '4K' CHECK (stream_quality IN ('SD', 'HD', '4K')),
    PRIMARY KEY (movie_id, platform_id),
    FOREIGN KEY (movie_id) REFERENCES movies(movie_id) ON DELETE CASCADE,
    FOREIGN KEY (platform_id) REFERENCES ott_platforms(platform_id) ON DELETE CASCADE
);

-- ----------------------------------------------------------------------------
-- 7. USERS TABLE
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    country VARCHAR(50) DEFAULT 'USA',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ----------------------------------------------------------------------------
-- 8. USER SUBSCRIPTIONS TABLE
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS user_subscriptions (
    subscription_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    platform_id INTEGER NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    is_active BOOLEAN DEFAULT 1 CHECK (is_active IN (0, 1)),
    UNIQUE (user_id, platform_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (platform_id) REFERENCES ott_platforms(platform_id) ON DELETE CASCADE
);

-- ----------------------------------------------------------------------------
-- 9. RATINGS & REVIEWS TABLE
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ratings_reviews (
    review_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    movie_id INTEGER NOT NULL,
    rating REAL NOT NULL CHECK (rating >= 1.0 AND rating <= 5.0),
    review_text TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (user_id, movie_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (movie_id) REFERENCES movies(movie_id) ON DELETE CASCADE
);

-- ----------------------------------------------------------------------------
-- 10. WATCH HISTORY TABLE
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS watch_history (
    watch_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    movie_id INTEGER NOT NULL,
    watched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    watched_duration_min INTEGER NOT NULL CHECK (watched_duration_min >= 0),
    completed BOOLEAN DEFAULT 0 CHECK (completed IN (0, 1)),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (movie_id) REFERENCES movies(movie_id) ON DELETE CASCADE
);

-- ============================================================================
-- PERFORMANCE INDEXES
-- ============================================================================
CREATE INDEX IF NOT EXISTS idx_movies_director ON movies(director_id);
CREATE INDEX IF NOT EXISTS idx_movies_rating ON movies(avg_rating DESC);
CREATE INDEX IF NOT EXISTS idx_ratings_movie ON ratings_reviews(movie_id);
CREATE INDEX IF NOT EXISTS idx_ratings_user ON ratings_reviews(user_id);
CREATE INDEX IF NOT EXISTS idx_watch_user ON watch_history(user_id);
CREATE INDEX IF NOT EXISTS idx_sub_user_active ON user_subscriptions(user_id, is_active);

-- ============================================================================
-- DATABASE TRIGGERS (Automated Business Logic)
-- Automatically update average rating of a movie when reviews are inserted,
-- updated, or deleted.
-- ============================================================================

-- Trigger 1: After Insert on ratings_reviews
CREATE TRIGGER IF NOT EXISTS trg_update_avg_rating_insert
AFTER INSERT ON ratings_reviews
BEGIN
    UPDATE movies
    SET avg_rating = ROUND((
        SELECT AVG(rating)
        FROM ratings_reviews
        WHERE movie_id = NEW.movie_id
    ), 2)
    WHERE movie_id = NEW.movie_id;
END;

-- Trigger 2: After Update on ratings_reviews
CREATE TRIGGER IF NOT EXISTS trg_update_avg_rating_update
AFTER UPDATE OF rating ON ratings_reviews
BEGIN
    UPDATE movies
    SET avg_rating = ROUND((
        SELECT AVG(rating)
        FROM ratings_reviews
        WHERE movie_id = NEW.movie_id
    ), 2)
    WHERE movie_id = NEW.movie_id;
END;

-- Trigger 3: After Delete on ratings_reviews
CREATE TRIGGER IF NOT EXISTS trg_update_avg_rating_delete
AFTER DELETE ON ratings_reviews
BEGIN
    UPDATE movies
    SET avg_rating = COALESCE((
        SELECT ROUND(AVG(rating), 2)
        FROM ratings_reviews
        WHERE movie_id = OLD.movie_id
    ), 0.0)
    WHERE movie_id = OLD.movie_id;
END;

-- ============================================================================
-- DATABASE VIEWS (Virtual Tables for Queries & Reporting)
-- ============================================================================

-- View 1: Complete Movie Catalog with aggregated Genres & Streaming Platforms
CREATE VIEW IF NOT EXISTS vw_movie_catalog AS
SELECT 
    m.movie_id,
    m.title,
    m.release_year,
    m.duration_min,
    m.age_rating,
    m.avg_rating,
    m.synopsis,
    COALESCE(d.name, 'Unknown') AS director_name,
    COALESCE(GROUP_CONCAT(DISTINCT g.genre_name), 'Unassigned') AS genres,
    COALESCE(GROUP_CONCAT(DISTINCT p.platform_name), 'None') AS streaming_platforms,
    COUNT(DISTINCT r.review_id) AS total_reviews
FROM movies m
LEFT JOIN directors d ON m.director_id = d.director_id
LEFT JOIN movie_genres mg ON m.movie_id = mg.movie_id
LEFT JOIN genres g ON mg.genre_id = g.genre_id
LEFT JOIN movie_platforms mp ON m.movie_id = mp.movie_id
LEFT JOIN ott_platforms p ON mp.platform_id = p.platform_id
LEFT JOIN ratings_reviews r ON m.movie_id = r.movie_id
GROUP BY m.movie_id;

-- View 2: User Subscription Overview
CREATE VIEW IF NOT EXISTS vw_user_subscription_status AS
SELECT 
    u.user_id,
    u.username,
    u.email,
    p.platform_name,
    p.monthly_price_usd,
    s.start_date,
    s.is_active
FROM users u
JOIN user_subscriptions s ON u.user_id = s.user_id
JOIN ott_platforms p ON s.platform_id = p.platform_id;
