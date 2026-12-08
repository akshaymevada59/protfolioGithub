-- ============================================================================
-- CineMatch: Movie & OTT Recommendation Database Management System
-- Seed Dataset (DML)
-- Realistic Movies, OTT Platforms, Subscriptions, Users, Ratings, & Watch History
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 1. SEED DIRECTORS
-- ----------------------------------------------------------------------------
INSERT INTO directors (director_id, name, nationality, birth_year) VALUES
(1, 'Christopher Nolan', 'British', 1970),
(2, 'Denis Villeneuve', 'Canadian', 1967),
(3, 'Quentin Tarantino', 'American', 1963),
(4, 'Martin Scorsese', 'American', 1942),
(5, 'Bong Joon-ho', 'South Korean', 1969),
(6, 'Greta Gerwig', 'American', 1983),
(7, 'Hayao Miyazaki', 'Japanese', 1941),
(8, 'David Fincher', 'American', 1962),
(9, 'Steven Spielberg', 'American', 1946),
(10, 'Ridley Scott', 'British', 1937),
(11, 'Chad Stahelski', 'American', 1968),
(12, 'James Cameron', 'Canadian', 1954);

-- ----------------------------------------------------------------------------
-- 2. SEED GENRES
-- ----------------------------------------------------------------------------
INSERT INTO genres (genre_id, genre_name) VALUES
(1, 'Action'),
(2, 'Sci-Fi'),
(3, 'Drama'),
(4, 'Crime'),
(5, 'Thriller'),
(6, 'Comedy'),
(7, 'Romance'),
(8, 'Animation'),
(9, 'Fantasy'),
(10, 'Mystery'),
(11, 'Adventure'),
(12, 'Biography');

-- ----------------------------------------------------------------------------
-- 3. SEED OTT PLATFORMS
-- ----------------------------------------------------------------------------
INSERT INTO ott_platforms (platform_id, platform_name, monthly_price_usd, website) VALUES
(1, 'Netflix', 15.99, 'https://www.netflix.com'),
(2, 'Amazon Prime Video', 8.99, 'https://www.primevideo.com'),
(3, 'Disney+ Hotstar', 10.99, 'https://www.disneyplus.com'),
(4, 'Apple TV+', 9.99, 'https://tv.apple.com'),
(5, 'HBO Max', 14.99, 'https://www.max.com'),
(6, 'Hulu', 7.99, 'https://www.hulu.com');

-- ----------------------------------------------------------------------------
-- 4. SEED MOVIES
-- ----------------------------------------------------------------------------
INSERT INTO movies (movie_id, title, release_year, duration_min, director_id, age_rating, avg_rating, synopsis) VALUES
(1, 'Inception', 2010, 148, 1, 'PG-13', 4.8, 'A thief who steals corporate secrets through dream-sharing technology is given the inverse task of planting an idea.'),
(2, 'Interstellar', 2014, 169, 1, 'PG-13', 4.9, 'When Earth becomes uninhabitable in the future, a farmer and ex-NASA pilot is tasked to pilot a spacecraft to find a new planet.'),
(3, 'The Dark Knight', 2008, 152, 1, 'PG-13', 4.9, 'When the menace known as the Joker wreaks havoc on Gotham, Batman must accept one of the greatest tests of his ability to fight injustice.'),
(4, 'Oppenheimer', 2023, 180, 1, 'R', 4.7, 'The story of American scientist J. Robert Oppenheimer and his role in the development of the atomic bomb.'),
(5, 'Dune: Part One', 2021, 155, 2, 'PG-13', 4.5, 'Paul Atreides arrives on Arrakis, the most dangerous and sand-covered planet in the universe, to ensure the future of his family.'),
(6, 'Dune: Part Two', 2024, 166, 2, 'PG-13', 4.8, 'Paul Atreides unites with Chani and the Fremen while seeking revenge against the conspirators who destroyed his family.'),
(7, 'Blade Runner 2049', 2017, 164, 2, 'R', 4.6, 'Young Blade Runner K discovers a long-buried secret that leads him to track down former Blade Runner Rick Deckard.'),
(8, 'Arrival', 2016, 116, 2, 'PG-13', 4.4, 'A linguist works with the military to communicate with alien lifeforms after twelve mysterious spacecraft appear around the world.'),
(9, 'Pulp Fiction', 1994, 154, 3, 'R', 4.8, 'The lives of two mob hitmen, a boxer, a gangster and his wife intertwine in four tales of violence and redemption.'),
(10, 'Django Unchained', 2012, 165, 3, 'R', 4.6, 'With the help of a German bounty-hunter, a freed slave sets out to rescue his wife from a brutal Mississippi plantation owner.'),
(11, 'Inglourious Basterds', 2009, 153, 3, 'R', 4.5, 'In Nazi-occupied France during WWII, a plan to assassinate Nazi leaders by a team of Jewish U.S. soldiers coincides with a theater owner''s vengeance.'),
(12, 'Goodfellas', 1990, 145, 4, 'R', 4.7, 'The story of Henry Hill and his life in the mafia, covering his relationship with his wife Karen and his mob partners.'),
(13, 'The Wolf of Wall Street', 2013, 180, 4, 'R', 4.4, 'Based on the true story of Jordan Belfort, from his rise to a wealthy stock-broker to his fall involving crime and corruption.'),
(14, 'Parasite', 2019, 132, 5, 'R', 4.9, 'Greed and class discrimination threaten the newly formed symbiotic relationship between the wealthy Park family and the destitute Kim clan.'),
(15, 'Memories of Murder', 2003, 132, 5, 'Not Rated', 4.6, 'In 1986, two detectives struggle with the case of multiple young women being found raped and murdered by an unknown culprit.'),
(16, 'Barbie', 2023, 114, 6, 'PG-13', 4.1, 'Barbie and Ken are having the time of their lives in Barbie Land. But when they go to the real world, they discover the perils of living among humans.'),
(17, 'Little Women', 2019, 135, 6, 'PG', 4.3, 'Jo March reflects back and forth on her life, telling the beloved story of the March sisters - four young women each determined to live life on her own terms.'),
(18, 'Spirited Away', 2001, 125, 7, 'PG', 4.9, 'During her family''s move to the suburbs, a sullen 10-year-old girl wanders into a world ruled by gods, witches, and spirits.'),
(19, 'Princess Mononoke', 1997, 134, 7, 'PG-13', 4.7, 'On a journey to find the cure for a Tatarigami curse, Ashitaka finds himself in the middle of a war between the forest gods and Tatara.'),
(20, 'Fight Club', 1999, 139, 8, 'R', 4.7, 'An insomniac office worker and a devil-may-care soap maker form an underground fight club that evolves into much more.'),
(21, 'Se7en', 1995, 127, 8, 'R', 4.8, 'Two detectives, a rookie and a veteran, hunt a serial killer who uses the seven deadly sins as his motives.'),
(22, 'Zodiac', 2007, 157, 8, 'R', 4.4, 'Between 1968 and 1983, a San Francisco cartoonist becomes an amateur detective obsessed with tracking down the Zodiac Killer.'),
(23, 'Jurassic Park', 1993, 127, 9, 'PG-13', 4.6, 'An industrialist invites a select group to visit his new theme park populated by cloned dinosaurs before it opens to the public.'),
(24, 'Catch Me If You Can', 2002, 141, 9, 'PG-13', 4.5, 'A seasoned FBI agent pursues Frank Abagnale Jr. who, before his 19th birthday, successfully forged millions of dollars worth of checks.'),
(25, 'Gladiator', 2000, 155, 10, 'R', 4.7, 'A former Roman General sets out to exact vengeance against the corrupt emperor who murdered his family and sent him into slavery.'),
(26, 'The Martian', 2015, 144, 10, 'PG-13', 4.5, 'An astronaut becomes stranded on Mars after his team assume him dead, and must rely on his ingenuity to signal to Earth.'),
(27, 'John Wick: Chapter 4', 2023, 169, 11, 'R', 4.5, 'John Wick uncovers a path to defeating The High Table, but before he can earn his freedom, he must face off against a new enemy.'),
(28, 'Avatar: The Way of Water', 2022, 192, 12, 'PG-13', 4.2, 'Jake Sully lives with his newfound family formed on the extrasolar moon Pandora. Once a familiar threat returns, Jake must work with the army of the Na''vi.');

-- ----------------------------------------------------------------------------
-- 5. SEED MOVIE_GENRES (Many-to-Many)
-- ----------------------------------------------------------------------------
INSERT INTO movie_genres (movie_id, genre_id) VALUES
-- Inception (Sci-Fi, Action, Thriller)
(1, 2), (1, 1), (1, 5),
-- Interstellar (Sci-Fi, Drama, Adventure)
(2, 2), (2, 3), (2, 11),
-- The Dark Knight (Action, Crime, Drama)
(3, 1), (3, 4), (3, 3),
-- Oppenheimer (Biography, Drama)
(4, 12), (4, 3),
-- Dune: Part One (Sci-Fi, Adventure)
(5, 2), (5, 11),
-- Dune: Part Two (Sci-Fi, Adventure, Action)
(6, 2), (6, 11), (6, 1),
-- Blade Runner 2049 (Sci-Fi, Mystery, Drama)
(7, 2), (7, 10), (7, 3),
-- Arrival (Sci-Fi, Drama, Mystery)
(8, 2), (8, 3), (8, 10),
-- Pulp Fiction (Crime, Drama)
(9, 4), (9, 3),
-- Django Unchained (Drama, Action)
(10, 3), (10, 1),
-- Inglourious Basterds (Adventure, Drama, Action)
(11, 11), (11, 3), (11, 1),
-- Goodfellas (Biography, Crime, Drama)
(12, 12), (12, 4), (12, 3),
-- The Wolf of Wall Street (Biography, Comedy, Crime)
(13, 12), (13, 6), (13, 4),
-- Parasite (Drama, Thriller, Comedy)
(14, 3), (14, 5), (14, 6),
-- Memories of Murder (Crime, Drama, Mystery)
(15, 4), (15, 3), (15, 10),
-- Barbie (Comedy, Fantasy, Adventure)
(16, 6), (16, 9), (16, 11),
-- Little Women (Drama, Romance)
(17, 3), (17, 7),
-- Spirited Away (Animation, Adventure, Fantasy)
(18, 8), (18, 11), (18, 9),
-- Princess Mononoke (Animation, Action, Adventure)
(19, 8), (19, 1), (19, 11),
-- Fight Club (Drama)
(20, 3),
-- Se7en (Crime, Drama, Mystery)
(21, 4), (21, 3), (21, 10),
-- Zodiac (Crime, Drama, Mystery)
(22, 4), (22, 3), (22, 10),
-- Jurassic Park (Action, Adventure, Sci-Fi)
(23, 1), (23, 11), (23, 2),
-- Catch Me If You Can (Biography, Crime, Drama)
(24, 12), (24, 4), (24, 3),
-- Gladiator (Action, Adventure, Drama)
(25, 1), (25, 11), (25, 3),
-- The Martian (Adventure, Drama, Sci-Fi)
(26, 11), (26, 3), (26, 2),
-- John Wick: Chapter 4 (Action, Crime, Thriller)
(27, 1), (27, 4), (27, 5),
-- Avatar: The Way of Water (Action, Adventure, Fantasy)
(28, 1), (28, 11), (28, 9);

-- ----------------------------------------------------------------------------
-- 6. SEED MOVIE_PLATFORMS (Availability)
-- ----------------------------------------------------------------------------
INSERT INTO movie_platforms (movie_id, platform_id, is_free_with_sub, stream_quality) VALUES
(1, 1, 1, '4K'), -- Inception on Netflix
(1, 2, 1, 'HD'), -- Inception on Prime
(2, 2, 1, '4K'), -- Interstellar on Prime
(2, 5, 1, '4K'), -- Interstellar on HBO Max
(3, 5, 1, '4K'), -- Dark Knight on HBO Max
(3, 1, 1, 'HD'), -- Dark Knight on Netflix
(4, 2, 1, '4K'), -- Oppenheimer on Prime
(5, 5, 1, '4K'), -- Dune 1 on HBO Max
(6, 5, 1, '4K'), -- Dune 2 on HBO Max
(7, 1, 1, '4K'), -- Blade Runner 2049 on Netflix
(8, 2, 1, '4K'), -- Arrival on Prime
(9, 1, 1, 'HD'), -- Pulp Fiction on Netflix
(10, 1, 1, '4K'), -- Django on Netflix
(11, 1, 1, '4K'), -- Inglourious Basterds on Netflix
(12, 5, 1, 'HD'), -- Goodfellas on HBO Max
(13, 1, 1, '4K'), -- Wolf of Wall Street on Netflix
(14, 5, 1, '4K'), -- Parasite on HBO Max
(14, 6, 1, 'HD'), -- Parasite on Hulu
(15, 6, 1, 'HD'), -- Memories of Murder on Hulu
(16, 5, 1, '4K'), -- Barbie on HBO Max
(17, 1, 1, 'HD'), -- Little Women on Netflix
(18, 5, 1, 'HD'), -- Spirited Away on HBO Max
(18, 1, 1, 'HD'), -- Spirited Away on Netflix
(19, 5, 1, 'HD'), -- Princess Mononoke on HBO Max
(20, 6, 1, 'HD'), -- Fight Club on Hulu
(21, 5, 1, '4K'), -- Se7en on HBO Max
(22, 2, 1, 'HD'), -- Zodiac on Prime
(23, 3, 1, '4K'), -- Jurassic Park on Disney+
(24, 1, 1, 'HD'), -- Catch Me If You Can on Netflix
(25, 2, 1, '4K'), -- Gladiator on Prime
(26, 3, 1, '4K'), -- The Martian on Disney+
(27, 2, 1, '4K'), -- John Wick 4 on Prime
(28, 3, 1, '4K'); -- Avatar 2 on Disney+

-- ----------------------------------------------------------------------------
-- 7. SEED USERS
-- ----------------------------------------------------------------------------
INSERT INTO users (user_id, username, email, country) VALUES
(1, 'alex_scifi', 'alex@example.com', 'USA'),
(2, 'sarah_cinephile', 'sarah@example.com', 'Canada'),
(3, 'raj_action', 'raj@example.com', 'India'),
(4, 'elena_drama', 'elena@example.com', 'UK'),
(5, 'david_classic', 'david@example.com', 'Australia'),
(6, 'chloe_anime', 'chloe@example.com', 'France'),
(7, 'marcus_thriller', 'marcus@example.com', 'USA'),
(8, 'priya_blockbusters', 'priya@example.com', 'India');

-- ----------------------------------------------------------------------------
-- 8. SEED USER_SUBSCRIPTIONS
-- ----------------------------------------------------------------------------
INSERT INTO user_subscriptions (user_id, platform_id, start_date, is_active) VALUES
-- Alex subscribes to Netflix & HBO Max
(1, 1, '2025-01-01', 1),
(1, 5, '2025-02-15', 1),
-- Sarah subscribes to Netflix, Prime, HBO Max, Hulu
(2, 1, '2024-11-01', 1),
(2, 2, '2024-12-01', 1),
(2, 5, '2025-01-10', 1),
(2, 6, '2025-03-01', 1),
-- Raj subscribes to Prime Video & Disney+
(3, 2, '2025-01-20', 1),
(3, 3, '2025-02-01', 1),
-- Elena subscribes to Netflix & Disney+
(4, 1, '2025-01-05', 1),
(4, 3, '2025-01-15', 1),
-- David subscribes to HBO Max & Prime
(5, 5, '2024-10-10', 1),
(5, 2, '2025-02-28', 1),
-- Chloe subscribes to Netflix & HBO Max (loves Ghibli)
(6, 1, '2025-01-12', 1),
(6, 5, '2025-02-01', 1),
-- Marcus subscribes to Prime & HBO Max
(7, 2, '2025-01-01', 1),
(7, 5, '2025-01-01', 1),
-- Priya subscribes to Disney+ & Netflix
(8, 1, '2025-02-10', 1),
(8, 3, '2025-02-10', 1);

-- ----------------------------------------------------------------------------
-- 9. SEED RATINGS & REVIEWS
-- ----------------------------------------------------------------------------
INSERT INTO ratings_reviews (user_id, movie_id, rating, review_text) VALUES
-- Alex (Sci-fi lover)
(1, 1, 5.0, 'Mind-bending masterpiece by Nolan.'),
(1, 2, 5.0, 'Hans Zimmer score and emotional depth are unmatched.'),
(1, 5, 4.5, 'Incredible world-building by Villeneuve.'),
(1, 6, 5.0, 'Even better than Part One. Absolute cinema!'),
(1, 7, 4.5, 'Stunning visuals and atmospheric soundtrack.'),

-- Sarah (Cinephile)
(2, 1, 4.5, 'Smart script and stellar ensemble cast.'),
(2, 9, 5.0, 'Quentin Tarantino at his storytelling peak.'),
(2, 14, 5.0, 'Brilliant social satire and pacing.'),
(2, 21, 4.5, 'Dark, gritty, and unforgettable ending.'),
(2, 12, 4.5, 'A quintessential mob drama.'),
(2, 15, 4.5, 'Bong Joon-ho masterwork.'),

-- Raj (Action & Adventure fan)
(3, 3, 5.0, 'Heath Ledger''s Joker is legendary.'),
(3, 27, 4.8, 'Top tier stunt choreography and action sequences.'),
(3, 25, 4.7, 'Russell Crowe gives a powerhouse performance.'),
(3, 23, 4.5, 'Timeless classic.'),

-- Elena (Drama / Emotional stories)
(4, 17, 5.0, 'Greta Gerwig brought so much heart to this adaptation.'),
(4, 16, 4.0, 'Fun and clever social commentary.'),
(4, 8, 4.5, 'Touching human connection story wrapped in sci-fi.'),

-- David (Crime & Classics)
(5, 12, 5.0, 'Ray Liotta and Joe Pesci are phenomenal.'),
(5, 13, 4.5, 'Wild, energetic, and darkly hilarious.'),
(5, 20, 4.5, 'A cult classic with a mind-blowing twist.'),
(5, 22, 4.0, 'Meticulous investigation and tension.'),

-- Chloe (Animation & Fantasy fan)
(6, 18, 5.0, 'Hayao Miyazaki''s magnum opus. Pure magic.'),
(6, 19, 5.0, 'Epic environmental tale with complex morality.'),
(6, 1, 4.0, 'Very imaginative concept.'),

-- Marcus (Thriller & Mystery)
(7, 21, 5.0, 'Fincher''s direction is relentless.'),
(7, 22, 4.5, 'The atmosphere of 1970s San Francisco is tangible.'),
(7, 15, 4.5, 'Gripping from start to finish.'),
(7, 9, 4.5, 'Iconic dialogue and nonlinear editing.'),

-- Priya (Sci-Fi & Blockbusters)
(8, 2, 5.0, 'Cried during the video transmission scene.'),
(8, 28, 4.0, 'Visuals are groundbreaking on the big screen.'),
(8, 4, 4.5, 'Chilling historical drama.');

-- ----------------------------------------------------------------------------
-- 10. SEED WATCH HISTORY
-- ----------------------------------------------------------------------------
INSERT INTO watch_history (user_id, movie_id, watched_duration_min, completed) VALUES
(1, 1, 148, 1),
(1, 2, 169, 1),
(1, 5, 155, 1),
(1, 6, 166, 1),
(1, 7, 164, 1),
(1, 8, 45, 0), -- partial watch
(2, 9, 154, 1),
(2, 14, 132, 1),
(2, 21, 127, 1),
(2, 12, 145, 1),
(3, 3, 152, 1),
(3, 27, 169, 1),
(3, 25, 155, 1),
(4, 17, 135, 1),
(4, 16, 114, 1),
(5, 12, 145, 1),
(5, 13, 180, 1),
(6, 18, 125, 1),
(6, 19, 134, 1),
(7, 21, 127, 1),
(7, 22, 157, 1),
(8, 2, 169, 1),
(8, 28, 192, 1);
