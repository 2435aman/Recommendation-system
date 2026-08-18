try:
    import streamlit as st
except Exception:
    # Fallback stub for environments where streamlit isn't installed (helps linters/IDEs)
    class _StreamlitStub:
        def markdown(self, text, unsafe_allow_html=False):
            print(text)
        def write(self, *args, **kwargs):
            print(*args)
        def button(self, *args, **kwargs):
            return False
    st = _StreamlitStub()
import pickle
import pandas as pd
import requests
from youtubesearchpython import VideosSearch
from system import login_page

# load = login_page()

with open('style.css') as f:
    st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

def get_trailer_url(movie_name):

    try:
        # Search for the movie name + "official trailer"
        query = f"{movie_name} official trailer"
        videos_search = VideosSearch(query, limit = 1)
        result = videos_search.result()

        if result['result']:
            # Extract the link of the first video result
            return result['result'][0]['link']
    except Exception as e:
        print(f"Error fetching trailer: {e}")
    return None

def get_watch_link(movie_title):
    # This searches JustWatch to show the user where they can stream it
    formatted_title = movie_title.replace(" ", "-").lower()
    return f"https://www.justwatch.com/in/search?q={movie_title}"

@st.cache_data(show_spinner=False)
def fetch_poster(movie_id):
    
    raw_id = str(movie_id).replace('tt', '')
    
    
    if len(raw_id) < 7:
        imdb_id = "tt" + raw_id.zfill(7)
    else:
        imdb_id = "tt" + raw_id

    
    url = f"https://www.omdbapi.com/?i={imdb_id}&apikey=9a2f77f3"
    
    try:
        response = requests.get(url, timeout=15)
        data = response.json()
        
        if data.get('Response') == "True" and data.get('Poster') != "N/A":
            return data['Poster']
        else:
            # Fallback placeholder
            return "https://via.placeholder.com/500x750.png?text=No+Poster+Found"
            
    except Exception as e:
        print(f"Connection Error: {e}")
        return "https://via.placeholder.com/500x750.png?text=Connection+Error"

# 3. Recommendation Logic
def recommend(movie):
    movie_index = movies[movies['title'] == movie].index[0]
    distances = similarity[movie_index]
    movies_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:7]
    
    recommended_movies = []
    recommended_posters = []
    for i in movies_list:
        movie_id = movies.iloc[i[0]].imdb_id
        recommended_movies.append(movies.iloc[i[0]].title)
        recommended_posters.append(fetch_poster(movie_id))
    return recommended_movies, recommended_posters

def load_data():
    movies_dict = pickle.load(open('movie_dict.pkl', 'rb'))
    movies = pd.DataFrame(movies_dict)
    similarity = pickle.load(open('similarity.pkl', 'rb'))
    return movies, similarity

movies, similarity = load_data()

def display_trending_section():
    st.markdown("<h2 style='color: white; margin-top: 30px;'>🔥Trending Now</h2>", unsafe_allow_html=True)
    
    if 'popularity' in movies.columns:
        trending_movies = movies.sort_values(by='popularity', ascending=False).head(10)
    elif 'vote_average' in movies.columns:
        trending_movies = movies.sort_values(by='vote_average', ascending=False).head(10)
    else:
        # Fallback: Just pick 10 random movies if no rating exists
        trending_movies = movies.sample(10)
    
    cols1 = st.columns(5)
    for i, col in enumerate(cols1):
        with col:
            # THIS IS THE "4 NUMBER CODE" (Ranking number)
            st.markdown(f"<h1 style='color: #E50914; font-size: 80px; margin-bottom: -50px; position: relative; z-index: 1; opacity: 0.8;'>{i+1}</h1>", unsafe_allow_html=True)
            
            movie_id = trending_movies.iloc[i].imdb_id
            poster_url = fetch_poster(movie_id)
            st.image(poster_url, width='stretch')

    # Row 2: Movies 6-10
    cols2 = st.columns(5)
    for i, col in enumerate(cols2):
        idx = i + 5
        with col:
            st.markdown(f"<h1 style='color: #E50914; font-size: 80px; margin-bottom: -50px; position: relative; z-index: 1; opacity: 0.8;'>{idx+1}</h1>", unsafe_allow_html=True)
            
            movie_id = trending_movies.iloc[idx].imdb_id
            poster_url = fetch_poster(movie_id)
            st.image(poster_url, width='stretch')

st.markdown('<script type="module" src="https://unpkg.com/ionicons@7.1.0/dist/ionicons/ionicons.esm.js"></script>', unsafe_allow_html=True)

st.markdown(f'''
    <div class="main-header">
        <div class="logo">🎬 </div>
        <div class="nav-links">
            <a class="nav-item" href="/gener.py"><ion-icon name="home-outline"></ion-icon> Home</a>
            <a class="nav-item" href="#"><ion-icon name="flame-outline"></ion-icon> Trending</a>
            <a class="nav-item" href="#"><ion-icon name="library-outline"></ion-icon>TV Shows</a>
            <a class="nav-item" href="#"><ion-icon name="home-outline"></ion-icon>New & Popular</a>
            <a class="nav-item" href="#"><ion-icon name="flame-outline"></ion-icon> My List</a>
        </div>
    </div>
''', unsafe_allow_html=True)

movie_list = movies['title'].values

selected_movie = st.selectbox(
    "Search or select a movie from the list",
    options=movie_list,
    index=None,
    placeholder=" 🔍 Type movie name here...",
    width='stretch',
)

if selected_movie:
    # 2. Filter movies based on search text
    filtered_movies = movies[movies['title'].str.contains(selected_movie, case=False, na=False)]
 
    if not filtered_movies.empty:
        st.markdown(f"`{selected_movie}`")
        
        # Display results in a grid
        search_cols = st.columns(5)
        for i, (idx, row) in enumerate(filtered_movies.head(10).iterrows()):
            with search_cols[i % 5]:
                # Use 'movie_id' or 'imdb_id' based on your column name
                poster = fetch_poster(row['imdb_id']) 
                st.image(poster, width='stretch')
                
                # Clicking this button replaces the old 'Recommend' button
                if st.button("Explore", key=f"search_{row['imdb_id']}"):
                    st.session_state.selected_movie = row['title']
                    st.rerun()
    else:
        st.warning("No movies found. Try another title!")

    if 'selected_movie' in st.session_state:
        st.divider()
        st.header(f"More Like '{st.session_state.selected_movie}'")
        with st.spinner('Connecting to Cinema Servers...'):
            names, posters = recommend(st.session_state.selected_movie)
            selected_movie_index = movies[movies['title'] == st.session_state.selected_movie].index[0]
            selected_movie_name = st.session_state.selected_movie
            selected_movie_id = movies[movies['title'] == selected_movie_name].iloc[0].imdb_id
            selected_poster = fetch_poster(selected_movie_id)
            movie_description = movies.iloc[selected_movie_index]['summary']
            
        col_main, col_spacer = st.columns([1, 2])
        with col_main:
            st.image(selected_poster, caption="Your Selection", width='stretch')
            trailer_link = get_trailer_url(selected_movie_name)
            with st.expander("🎬 View Trailer"):
                if trailer_link:
                    st.video(trailer_link)
                else:
                    st.write("Trailer not available.")
            watch_link = get_watch_link(selected_movie_name)
            st.markdown(f"[➡️ Where to Watch]({watch_link})", unsafe_allow_html=True)
        st.write(movie_description)
        st.divider()

        st.subheader("Recommended for you")
        names, posters = recommend(selected_movie_name)
        
        cols = st.columns(6)
        for idx, col in enumerate(cols):
            with col:
                st.text(names[idx])
                st.image(posters[idx])
        st.divider()
    
display_trending_section()

st.markdown("<h2 style='color: white;'>Reasons to Join</h2>", unsafe_allow_html=True)
col1, col2, col3, col4 = st.columns(4)

reasons = [
    {
        "icon": "tv-outline",
        "title": "Enjoy on your TV",
        "text": "Watch on Smart TVs, Playstation, Xbox, Chromecast, Apple TV, Blu-ray players and more."
    },
    {
        "icon": "download-outline",
        "title": "Download to watch",
        "text": "Save your favorites easily and always have something to watch offline."
    },
    {
        "icon": "infinite-outline",
        "title": "Watch everywhere",
        "text": "Stream unlimited movies and TV shows on your phone, tablet, laptop, and TV."
    },
    {
        "icon": "happy-outline",
        "title": "Create profiles",
        "text": "Send kids on adventures with their favorite characters in a space made just for them."
    }
]
cols = [col1, col2, col3, col4]
for i, col in enumerate(cols):
    with col:
        st.markdown(f"""
            <div class="reason-card">
                <div class="reason-icon"><ion-icon name="{reasons[i]['icon']}"></ion-icon></div>
                <div class="reason-title">{reasons[i]['title']}</div>
                <div class="reason-text">{reasons[i]['text']}</div>
            </div>
        """, unsafe_allow_html=True)

st.write("##")
st.markdown("<h2 style='color: white;'>Frequently Asked Questions</h2>", unsafe_allow_html=True)

with st.expander("What is Bollywood AI?"):
    st.write("Bollywood AI is a personalized recommendation engine that helps you find your next favorite movie using advanced machine learning.")

with st.expander("Is it free to use?"):
    st.write("Yes! This project is built for movie lovers to explore the world of cinema without any subscription.")

with st.expander("How do the recommendations work?"):
    st.write("We use Content-Based Filtering, analyzing movie tags, genres, and descriptions to find movies most similar to the ones you love.")        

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

