import requests
import base64
import os

# ===============================
# Spotify Credentials
# ===============================
SPOTIFY_CLIENT_ID = os.environ.get("SPOTIFY_CLIENT_ID")
SPOTIFY_CLIENT_SECRET = os.environ.get("SPOTIFY_CLIENT_SECRET")

if not SPOTIFY_CLIENT_ID or not SPOTIFY_CLIENT_SECRET:
    raise EnvironmentError("Set SPOTIFY_CLIENT_ID and SPOTIFY_CLIENT_SECRET in your environment variables.")

# ===============================
# Get Spotify Access Token
# ===============================
def get_spotify_token():
    url = "https://accounts.spotify.com/api/token"
    headers = {}
    data = {"grant_type": "client_credentials"}

    auth_str = f"{SPOTIFY_CLIENT_ID}:{SPOTIFY_CLIENT_SECRET}"
    b64_auth = base64.b64encode(auth_str.encode()).decode()
    headers["Authorization"] = f"Basic {b64_auth}"

    response = requests.post(url, headers=headers, data=data)
    if response.status_code != 200:
        raise Exception(f"Spotify token request failed: {response.text}")

    token = response.json().get("access_token")
    return token

# ===============================
# Get Tracks by Genre
# ===============================
def get_tracks_by_genre(token, genre, limit=3):
    url = "https://api.spotify.com/v1/search"
    headers = {"Authorization": f"Bearer {token}"}
    params = {
        "q": f"genre:{genre}",
        "type": "track",
        "limit": limit
    }

    response = requests.get(url, headers=headers, params=params)
    if response.status_code != 200:
        raise Exception(f"Spotify track request failed: {response.text}")

    data = response.json()
    tracks = []
    for item in data.get("tracks", {}).get("items", []):
        tracks.append({
            "name": item["name"],
            "artists": [artist["name"] for artist in item["artists"]],
            "url": item["external_urls"]["spotify"]
        })

    return tracks
