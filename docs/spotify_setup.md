Spotify Developer Setup
1. Overview

This document explains how we integrate Spotify with our EmoTune project, including setup, token management, and backend API usage.

We are currently using Client Credentials Flow for server-to-server song recommendations. User login flow (Authorization Code Flow) will be added in a future milestone for full playback.

2. Spotify Developer Account

Create a Spotify Developer account
.

Create a new Spotify app to obtain:

Client ID

Client Secret

Add Redirect URIs for your app. For local development, use:

http://127.0.0.1:3000/callback


Store the Client ID and Client Secret in .env (never commit to GitHub).
Keep a .env.example with placeholders in the repo.

SPOTIFY_CLIENT_ID=your_client_id_here
SPOTIFY_CLIENT_SECRET=your_client_secret_here

3. Auth Flow
3.1 Client Credentials Flow (Current)

Used for server-to-server song recommendations by emotion.

Steps:

Backend sends Client ID and Client Secret to Spotify Accounts Service.

Spotify returns a short-lived access token (~1 hour).

Backend uses this token to request song recommendations.

No user login is required.

3.2 Authorization Code Flow (Future)

Used for full Spotify playback for users.

Steps:

Frontend redirects user to Spotify login page.

User grants permissions.

Backend receives authorization code.

Backend exchanges code for access token and refresh token.

Backend uses access token for API calls and refresh token to get a new access token when it expires.

4. Token Flow Diagram
   ┌───────────────┐
   │   Backend     │
   │  (Flask API) │
   └───────┬──────┘
           │
           │ Requests token from Spotify API
           │ (Client Credentials / Authorization Code)
           ▼
   ┌───────────────┐
   │   Spotify     │
   │   Accounts    │
   │   Service     │
   └───────┬──────┘
           │
           │ Returns access token (and refresh token if user login flow)
           ▼
   ┌───────────────┐
   │   Backend     │
   │  stores token │
   └───────┬──────┘
           │
           │ Uses token to call Spotify Web API endpoints
           ▼
   ┌───────────────┐
   │   Spotify     │
   │    Web API    │
   └───────────────┘

5. Backend Responsibilities

Keep Client Secret and refresh tokens secure.

Refresh access tokens automatically if expired.

Provide endpoints for frontend to get song recommendations without exposing secrets.

6. Example Backend Usage
from app.utils.spotify import get_spotify_token, get_tracks_by_genre

# Get access token
token = get_spotify_token()

# Request tracks by emotion/genre
tracks = get_tracks_by_genre(token, "happy")

# Return song info to frontend
return {"song": tracks[0]["name"], "artist": tracks[0]["artist"]}

7. Notes

Client Credentials Flow is sufficient for now since the frontend only displays recommended songs.

For full playback and user-specific features, we will implement the Authorization Code Flow in Milestone 2.

Keep secrets in .env and never push them to GitHub.