import os
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
from dotenv import load_dotenv

# Load secrets from .env
load_dotenv()

CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID")
CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET")

# Authentication flow (Client Credentials)
def get_spotify_client():
    auth_manager = SpotifyClientCredentials(
        client_id=CLIENT_ID,
        client_secret=CLIENT_SECRET
    )
    sp = spotipy.Spotify(auth_manager=auth_manager)
    return sp

# Example: Get tracks for a mood/genre
def get_tracks_by_genre(genre="happy"):
    sp = get_spotify_client()
    results = sp.search(q=f"genre:{genre}", type="track", limit=10)
    return results["tracks"]["items"]
