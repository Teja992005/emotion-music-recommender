from fastapi import APIRouter
from app.services.spotify_service import get_tracks_by_genre

router = APIRouter()

@router.get("/spotify/{genre}")
def fetch_tracks(genre: str):
    tracks = get_tracks_by_genre(genre)
    return [{"name": t["name"], "artist": t["artists"][0]["name"]} for t in tracks]
