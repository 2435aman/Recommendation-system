import streamlit as st
import pandas as pd
import requests

with open('style.css') as f:
    st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

st.set_page_config(layout="wide")
st.set_page_config(page_title="Genre Explorer", layout="wide")

st.markdown("""
<style>
    /* 1. Page Background & Fade-in animation */
    .stApp {
        background-color: #05070a;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }

    /* 2. Poster Container Styling */
    [data-testid="stVerticalBlock"] > div:has(img) {
        animation: fadeIn 0.8s ease-out;
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        cursor: pointer;
        padding: 5px;
    }

    /* 3. The "Netflix" Hover Effect */
    [data-testid="stImage"] img {
        border-radius: 8px;
        height: 350px !important;
        object-fit: cover;
        transition: all 0.4s ease;
        border: 2px solid transparent;
    }

    [data-testid="stImage"] img:hover {
        transform: scale(1.05);
        border: 2px solid #E50914;
        box-shadow: 0px 10px 30px rgba(229, 9, 20, 0.4);
        z-index: 100;
    }

    /* 4. Glassmorphism for the Genre Selector */
    div[data-baseweb="select"] {
        background: rgba(255, 255, 255, 0.05) !important;
        backdrop-filter: blur(10px);
        border-radius: 10px;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }

    /* 5. Glowing Button Animation */
    div.stButton > button {
        background: linear-gradient(90deg, #E50914, #b00710) !important;
        border-radius: 20px !important;
        font-weight: bold !important;
        letter-spacing: 1px;
        transition: 0.3s !important;
    }

    div.stButton > button:hover {
        box-shadow: 0px 0px 15px #E50914 !important;
        transform: scale(1.02);
    }
</style>
""", unsafe_allow_html=True) 

@st.cache_data
def load_data():
    movies = pd.read_pickle('movie_dict.pkl')
    return pd.DataFrame(movies)

movies = load_data()

# --- HELPER FUNCTION ---
def fetch_poster(movie_id):
    url = f"https://www.omdbapi.com/?i={movie_id}&apikey=9a2f77f3"
    try:
        data = requests.get(url).json()
        return data['Poster']
    except:
        return "https://via.placeholder.com/500x750.png?text=No+Poster"

st.markdown('<script type="module" src="https://unpkg.com/ionicons@7.1.0/dist/ionicons/ionicons.esm.js"></script>', unsafe_allow_html=True)

st.markdown(f'''
    <div class="main-header">
        <div class="logo">🎬 </div>
        <div class="nav-links">
            <a class="nav-item" href="/main"><ion-icon name="home-outline"></ion-icon> Home</a>
            <a class="nav-item" href="#"><ion-icon name="flame-outline"></ion-icon> Trending</a>
            <a class="nav-item" href="#"><ion-icon name="library-outline"></ion-icon>TV Shows</a>
            <a class="nav-item" href="#"><ion-icon name="home-outline"></ion-icon>New & Popular</a>
            <a class="nav-item" href="#"><ion-icon name="flame-outline"></ion-icon> My List</a>
        </div>
    </div>
''', unsafe_allow_html=True)

st.markdown("""
    <h1 style='text-align: center; color: white; font-family: sans-serif;'>
        <span style='color: #E50914;'>🎭</span> MOOD EXPLORER
    </h1>
    <p style='text-align: center; color: #b3b3b3;'>Curated cinema based on how you feel.</p>
""", unsafe_allow_html=True)

# Selection row
col_space1, col_input, col_space2 = st.columns([1, 2, 1])
with col_input:
    genres = ['Action', 'Comedy', 'Drama', 'Horror', 'Romance', 'Sci-Fi', 'Thriller']
    selected_genre = st.selectbox("Category of movies", genres, index=0)

st.divider()

# --- THE GRID ---
if selected_genre:
    # Adding a subtle loading spinner for that 'fetching data' feel
    with st.spinner(f"Curating {selected_genre} hits..."):
        filtered_df = movies[movies['genres'].str.contains(selected_genre, case=False, na=False)].head(15)
        
        if not filtered_df.empty:
            n_cols = 5
            for i in range(0, len(filtered_df), n_cols):
                batch = filtered_df.iloc[i:i+n_cols]
                cols = st.columns(n_cols)
                
                for index, (df_idx, row) in enumerate(batch.iterrows()):
                    with cols[index]:
                        m_id = row['id'] if 'id' in row else row['imdb_id']
                        poster = fetch_poster(m_id)
                        
                        # Use a container to apply the fade-in animation
                        with st.container():
                            st.image(poster, width='stretch')
                            st.markdown(f'<div class="movie-title">{row["title"]}</div>', unsafe_allow_html=True)
                            
                            if st.button("Watch", key=f"adv_{df_idx}"):
                                # This could trigger a modal or a new section
                                st.write() 
        else:
            st.error("No matches found for this category.")

# --- FOOTER ---
st.markdown("""
    <div class="footer">
        <div class="footer-content">
            <div>
                <p><a href="#">FAQ</a></p>
                <p><a href="#">Investor Relations</a></p>
                <p><a href="#">Privacy</a></p>
                <p><a href="#">Speed Test</a></p>
            </div>
            <div>
                <p><a href="#">Help Centre</a></p>
                <p><a href="#">Jobs</a></p>
                <p><a href="#">Cookie Preferences</a></p>
                <p><a href="#">Legal Notices</a></p>
            </div>
            <div>
                <p><a href="#">Account</a></p>
                <p><a href="#">Ways to Watch</a></p>
                <p><a href="#">Corporate Information</a></p>
                <p><a href="#">Only on BollywoodAI</a></p>
            </div>
            <div>
                <p><a href="#">Media Centre</a></p>
                <p><a href="#">Terms of Use</a></p>
                <p><a href="#">Contact Us</a></p>
            </div>
        </div>
        <div class="made-in">
            🇮🇳 Made with ❤️ for Bollywood Fans
        </div>
        <p style="font-size: 11px; margin-top: 10px;">© 2026 Bollywood Movie Recommender System</p>
    </div>
""", unsafe_allow_html=True)

