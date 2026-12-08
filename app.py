"""
CineMatch: Movie & OTT Recommendation System
A modern streaming and recommendation platform.
"""

import streamlit as st
import pandas as pd
import db_manager

# Page Configuration
st.set_page_config(
    page_title="CineMatch | Movie & OTT Recommender",
    page_icon="🍿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling for Cinematic Dark Mode
st.markdown("""
<style>
    /* Global styles */
    .stApp {
        background-color: #0F1016;
        color: #F3F4F6;
    }
    
    /* Header styling */
    .app-title {
        font-size: 2.3rem;
        font-weight: 800;
        background: linear-gradient(90deg, #E50914, #FFA07A);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 2px;
    }
    .app-subtitle {
        font-size: 1rem;
        color: #9CA3AF;
        margin-bottom: 24px;
    }

    /* Movie card styling */
    .movie-card {
        background: #181924;
        border: 1px solid #282A3A;
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 16px;
        transition: transform 0.2s ease, border-color 0.2s ease;
        height: 100%;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    .movie-card:hover {
        border-color: #E50914;
        transform: translateY(-2px);
    }
    .movie-title {
        font-size: 1.15rem;
        font-weight: 700;
        color: #FFFFFF;
        margin-bottom: 4px;
    }
    .movie-meta {
        font-size: 0.85rem;
        color: #9CA3AF;
        margin-bottom: 8px;
    }
    .rating-badge {
        background-color: #F59E0B;
        color: #111827;
        font-weight: bold;
        padding: 2px 7px;
        border-radius: 6px;
        font-size: 0.8rem;
        display: inline-block;
        margin-bottom: 8px;
    }
    .match-pill {
        background-color: #10B981;
        color: #FFFFFF;
        font-weight: 600;
        padding: 2px 8px;
        border-radius: 6px;
        font-size: 0.78rem;
        display: inline-block;
        margin-bottom: 8px;
    }
    .genre-tag {
        background-color: #26293D;
        color: #CBD5E1;
        font-size: 0.75rem;
        padding: 2px 8px;
        border-radius: 12px;
        display: inline-block;
        margin-right: 4px;
        margin-bottom: 4px;
    }
    .platform-tag {
        background-color: #312E81;
        color: #C7D2FE;
        font-size: 0.75rem;
        font-weight: 600;
        padding: 2px 8px;
        border-radius: 6px;
        display: inline-block;
        margin-right: 4px;
        margin-top: 6px;
    }
    .synopsis-text {
        font-size: 0.85rem;
        color: #94A3B8;
        line-height: 1.4;
        margin: 8px 0;
    }
    
    /* User profile card */
    .profile-box {
        background: #181924;
        border: 1px solid #282A3A;
        border-radius: 10px;
        padding: 14px;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

# Ensure DB is initialized
db_manager.init_db()

# -----------------------------------------------------------------------------
# SIDEBAR: USER PROFILE & SUBSCRIPTIONS
# -----------------------------------------------------------------------------
st.sidebar.markdown("### 👤 User Profile")
users = db_manager.get_all_users()
user_options = {f"{u['username']} ({u['country']})": u['user_id'] for u in users}
selected_label = st.sidebar.selectbox("Switch Active User:", list(user_options.keys()))
active_user_id = user_options[selected_label]

profile = db_manager.get_user_profile(active_user_id)
user_info = profile["user"]
subs = profile["subscriptions"]
history = profile["history"]

# Display Subscriptions in Sidebar
st.sidebar.markdown("#### 📺 Active Subscriptions")
if subs:
    active_subs = [s for s in subs if s['is_active']]
    if active_subs:
        for s in active_subs:
            st.sidebar.markdown(f"🟢 **{s['platform_name']}** (`${s['monthly_price_usd']}/mo`)")
    else:
        st.sidebar.caption("No active subscriptions.")
else:
    st.sidebar.caption("No subscriptions found.")

# Display Watch History in Sidebar
st.sidebar.markdown("#### 🕒 Recent Watch History")
if history:
    for h in history[:4]:
        st.sidebar.markdown(f"• **{h['title']}** (Rating: `{h['user_rating']}`)")
else:
    st.sidebar.caption("No watch history recorded.")

st.sidebar.divider()
st.sidebar.caption("🎬 CineMatch Movie & OTT Recommendation Engine")

# -----------------------------------------------------------------------------
# MAIN VIEW: STREAMING & RECOMMENDATION HUB
# -----------------------------------------------------------------------------
st.markdown('<div class="app-title">🍿 CineMatch</div>', unsafe_allow_html=True)
st.markdown(f'<div class="app-subtitle">Welcome back, <b>{user_info["username"]}</b>! Discover personalized movies streaming across your favorite OTT platforms.</div>', unsafe_allow_html=True)

# Main Navigation Tabs
tab_recs, tab_catalog, tab_rate = st.tabs([
    "🎯 Recommended For You",
    "🎬 Browse All Movies",
    "⭐ Rate & Review a Movie"
])

# =============================================================================
# TAB 1: RECOMMENDATIONS
# =============================================================================
with tab_recs:
    rec_type = st.radio(
        "Recommendation Filter:",
        ["✨ Top Personalized Matches", "📺 Ready to Stream (On Your Subscriptions)", "👥 Viewers Like You Also Liked"],
        horizontal=True
    )
    st.write("")

    # --- Mode 1: Top Personalized Matches ---
    if rec_type == "✨ Top Personalized Matches":
        st.markdown("#### ✨ Curated Based on Your Taste & Genre Preferences")
        rec_data = db_manager.recommend_content_based(active_user_id, limit=6)
        movies = rec_data["results"]

        if movies:
            cols = st.columns(3)
            for i, m in enumerate(movies):
                with cols[i % 3]:
                    match_pct = min(int(m['match_score'] * 20), 99)
                    genres_list = m['genres'].split(',') if m['genres'] else []
                    genre_badges = "".join([f'<span class="genre-tag">{g.strip()}</span>' for g in genres_list])
                    platforms_list = m['platforms'].split(',') if m['platforms'] else []
                    platform_badges = "".join([f'<span class="platform-tag">📺 {p.strip()}</span>' for p in platforms_list])

                    st.markdown(f"""
                    <div class="movie-card">
                        <div>
                            <span class="match-pill">{match_pct}% Match</span>
                            <span class="rating-badge">⭐ {m['avg_rating']}</span>
                            <div class="movie-title">{m['title']}</div>
                            <div class="movie-meta">{m['release_year']} • Dir. {m['director_name']}</div>
                            <div style="margin-bottom: 8px;">{genre_badges}</div>
                            <div class="synopsis-text">{m['synopsis']}</div>
                        </div>
                        <div>
                            <div style="margin-top: 8px;">{platform_badges or '<span class="platform-tag">Rental Only</span>'}</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    st.write("")
        else:
            st.info("No recommendations found. Rate more movies to calibrate your personalized feed!")

    # --- Mode 2: Ready to Stream on Active Subscriptions ---
    elif rec_type == "📺 Ready to Stream (On Your Subscriptions)":
        st.markdown("#### 📺 Included With Your Active OTT Plans (No Extra Paywall)")
        plat_data = db_manager.recommend_platform_aware(active_user_id, limit=6)
        movies = plat_data["results"]

        if movies:
            cols = st.columns(3)
            for i, m in enumerate(movies):
                with cols[i % 3]:
                    genres_list = m['genres'].split(',') if m['genres'] else []
                    genre_badges = "".join([f'<span class="genre-tag">{g.strip()}</span>' for g in genres_list])
                    platforms_list = m['available_platforms'].split(',') if m['available_platforms'] else []
                    platform_badges = "".join([f'<span class="platform-tag">▶ Stream on {p.strip()}</span>' for p in platforms_list])

                    st.markdown(f"""
                    <div class="movie-card">
                        <div>
                            <span class="rating-badge">⭐ {m['avg_rating']}</span>
                            <div class="movie-title">{m['title']}</div>
                            <div class="movie-meta">{m['release_year']} • Dir. {m['director_name']}</div>
                            <div style="margin-bottom: 8px;">{genre_badges}</div>
                            <div class="synopsis-text">{m['synopsis']}</div>
                        </div>
                        <div>
                            <div style="margin-top: 8px;">{platform_badges}</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    st.write("")
        else:
            st.warning("No unwatched movies found on your current subscribed services.")

    # --- Mode 3: Collaborative Filtering ---
    elif rec_type == "👥 Viewers Like You Also Liked":
        st.markdown("#### 👥 Movies Highly Rated by Viewers With Similar Tastes")
        collab_data = db_manager.recommend_collaborative(active_user_id, limit=6)
        movies = collab_data["results"]

        if movies:
            cols = st.columns(3)
            for i, m in enumerate(movies):
                with cols[i % 3]:
                    genres_list = m['genres'].split(',') if m['genres'] else []
                    genre_badges = "".join([f'<span class="genre-tag">{g.strip()}</span>' for g in genres_list])
                    platforms_list = m['platforms'].split(',') if m['platforms'] else []
                    platform_badges = "".join([f'<span class="platform-tag">📺 {p.strip()}</span>' for p in platforms_list])

                    st.markdown(f"""
                    <div class="movie-card">
                        <div>
                            <span class="match-pill">👥 {m['peer_recommend_count']} Similar Users Liked This</span>
                            <span class="rating-badge">⭐ {m['avg_rating']}</span>
                            <div class="movie-title">{m['title']}</div>
                            <div class="movie-meta">{m['release_year']} • Dir. {m['director_name']}</div>
                            <div style="margin-bottom: 8px;">{genre_badges}</div>
                            <div class="synopsis-text">{m['synopsis']}</div>
                        </div>
                        <div>
                            <div style="margin-top: 8px;">{platform_badges or '<span class="platform-tag">Rental Only</span>'}</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    st.write("")
        else:
            st.info("No collaborative matches found yet for this user profile.")

# =============================================================================
# TAB 2: COMPLETE MOVIE CATALOG
# =============================================================================
with tab_catalog:
    st.markdown("#### 🎬 Search & Explore Movies")

    col_s1, col_s2, col_s3 = st.columns([2, 1, 1])
    with col_s1:
        search_query = st.text_input("Search by title or director:", "", placeholder="e.g. Inception, Christopher Nolan...")
    with col_s2:
        genre_filter = st.selectbox("Genre:", ["All", "Action", "Sci-Fi", "Drama", "Crime", "Animation", "Comedy", "Thriller", "Adventure"])
    with col_s3:
        platform_filter = st.selectbox("OTT Platform:", ["All", "Netflix", "Amazon Prime Video", "Disney+ Hotstar", "HBO Max", "Hulu"])

    all_movies = db_manager.get_all_movies(search_query, genre_filter, platform_filter)

    if all_movies:
        st.write(f"Displaying **{len(all_movies)}** title(s):")
        cols = st.columns(3)
        for i, m in enumerate(all_movies):
            with cols[i % 3]:
                genres_list = m['genres'].split(',') if m['genres'] else []
                genre_badges = "".join([f'<span class="genre-tag">{g.strip()}</span>' for g in genres_list])
                platforms_list = m['streaming_platforms'].split(',') if m['streaming_platforms'] else []
                platform_badges = "".join([f'<span class="platform-tag">📺 {p.strip()}</span>' for p in platforms_list])

                st.markdown(f"""
                <div class="movie-card">
                    <div>
                        <span class="rating-badge">⭐ {m['avg_rating']}</span>
                        <div class="movie-title">{m['title']}</div>
                        <div class="movie-meta">{m['release_year']} • {m['duration_min']} min • {m['age_rating']}</div>
                        <div class="movie-meta">Dir. {m['director_name']}</div>
                        <div style="margin-bottom: 8px;">{genre_badges}</div>
                        <div class="synopsis-text">{m['synopsis']}</div>
                    </div>
                    <div>
                        <div style="margin-top: 8px;">{platform_badges}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                st.write("")
    else:
        st.info("No movies matched your search criteria.")

# =============================================================================
# TAB 3: RATE & REVIEW
# =============================================================================
with tab_rate:
    st.markdown("#### ⭐ Rate & Review a Movie")
    st.caption("Submit your rating to update your recommendations.")

    movies_catalog = db_manager.get_all_movies()
    movie_choices = {f"{m['title']} ({m['release_year']}) - Current: ⭐ {m['avg_rating']}": m['movie_id'] for m in movies_catalog}

    c_r1, c_r2 = st.columns(2)
    with c_r1:
        sel_movie_label = st.selectbox("Choose a Movie:", list(movie_choices.keys()))
        target_movie_id = movie_choices[sel_movie_label]
        rating_val = st.slider("Your Rating (Stars):", min_value=1.0, max_value=5.0, value=5.0, step=0.5)

    with c_r2:
        review_note = st.text_area("Your Review:", "Brilliant storytelling and direction. Highly recommended!")

    if st.button("Submit Review", type="primary"):
        res = db_manager.add_or_update_review(active_user_id, target_movie_id, rating_val, review_note)
        st.success(f"Review for **{res['movie_title']}** saved successfully!")
        
        m1, m2 = st.columns(2)
        with m1:
            st.metric("Previous Movie Rating", f"{res['rating_before']} ⭐")
        with m2:
            st.metric("New Movie Rating", f"{res['rating_after']} ⭐", delta=round(res['rating_after'] - res['rating_before'], 2))
