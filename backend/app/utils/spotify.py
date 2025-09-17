import os
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

SPOTIFY_CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID")
SPOTIFY_CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET")

# ===============================
# Get Spotify Token (Client Credentials Flow)
# ===============================
def get_spotify_token():
    """
    Obtain a Spotify API access token using Client Credentials Flow
    """
    auth_url = "https://accounts.spotify.com/api/token"
    auth_response = requests.post(auth_url, {
        "grant_type": "client_credentials",
        "client_id": SPOTIFY_CLIENT_ID,
        "client_secret": SPOTIFY_CLIENT_SECRET
    })

    if auth_response.status_code != 200:
        raise Exception(f"Failed to get Spotify token: {auth_response.text}")

    token_info = auth_response.json()
    return token_info["access_token"]

# ===============================
# Get Tracks by Genre
# ===============================
def get_tracks_by_genre(token, genre, limit=5):
    """
    Fetch top tracks from Spotify for a given genre
    """
    headers = {
        "Authorization": f"Bearer {token}"
    }

    # Use Spotify's Search API to get playlists for the genre
    search_url = "https://api.spotify.com/v1/search"
    params = {
        "q": genre,
        "type": "playlist",
        "limit": 1
    }

    search_response = requests.get(search_url, headers=headers, params=params)
    if search_response.status_code != 200:
        raise Exception(f"Failed to search Spotify: {search_response.text}")

    playlists = search_response.json().get("playlists", {}).get("items", [])
    if not playlists:
        return []

    # Get tracks from the first playlist
    playlist_id = playlists[0]["id"]
    tracks_url = f"https://api.spotify.com/v1/playlists/{playlist_id}/tracks"
    tracks_response = requests.get(tracks_url, headers=headers, params={"limit": limit})
    if tracks_response.status_code != 200:
        raise Exception(f"Failed to get tracks: {tracks_response.text}")

    items = tracks_response.json().get("items", [])
    track_list = []
    for item in items:
        track = item.get("track", {})
        track_info = {
            "name": track.get("name"),
            "artist": ", ".join([artist["name"] for artist in track.get("artists", [])]),
            "spotify_url": track.get("external_urls", {}).get("spotify")
        }
        track_list.append(track_info)

    return track_list
