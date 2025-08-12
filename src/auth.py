import os
from dotenv import load_dotenv
from google_auth_oauthlib.flow import Flow
from google.oauth2.credentials import Credentials
from itsdangerous import URLSafeTimedSerializer
from fastapi import Request, HTTPException

# Load environment variables
load_dotenv()

# Constants
CLIENT_SECRETS_FILE = 'credentials.json'
SCOPES = [
    'https://www.googleapis.com/auth/drive.readonly',
    'https://www.googleapis.com/auth/userinfo.profile',
    'https://www.googleapis.com/auth/userinfo.email'
]
REDIRECT_URI = 'http://localhost:8000/auth/callback'
SECRET_KEY = os.getenv("SECRET_KEY")

# Check for SECRET_KEY
if not SECRET_KEY:
    raise ValueError("No SECRET_KEY set for Flask session management")

# Serializer for session data
serializer = URLSafeTimedSerializer(SECRET_KEY)

def get_google_auth_flow():
    """
    Creates and returns a Google OAuth 2.0 flow object.
    """
    return Flow.from_client_secrets_file(
        CLIENT_SECRETS_FILE,
        scopes=SCOPES,
        redirect_uri=REDIRECT_URI
    )

def get_current_user(request: Request):
    """
    FastAPI dependency to get the current user's credentials from the session cookie.
    """
    session_cookie = request.cookies.get("session")
    if not session_cookie:
        return None
    try:
        data = serializer.loads(session_cookie, max_age=3600) # 1 hour expiry
        return Credentials(**data)
    except Exception:
        return None

def get_current_user_ws(websocket: 'WebSocket'):
    """
    A function to get the current user's credentials from the session cookie for WebSockets.
    """
    session_cookie = websocket.cookies.get("session")
    if not session_cookie:
        return None
    try:
        data = serializer.loads(session_cookie, max_age=3600)
        return Credentials(**data)
    except Exception:
        return None

def create_session_cookie(credentials: Credentials):
    """
    Creates a session cookie with the user's credentials.
    """
    return serializer.dumps(credentials_to_dict(credentials))

def credentials_to_dict(credentials):
    """
    Converts Google OAuth2 credentials to a dictionary.
    """
    return {
        'token': credentials.token,
        'refresh_token': credentials.refresh_token,
        'token_uri': credentials.token_uri,
        'client_id': credentials.client_id,
        'client_secret': credentials.client_secret,
        'scopes': credentials.scopes
    }
