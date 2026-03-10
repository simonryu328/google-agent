import os
import json
from dotenv import load_dotenv
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from google.auth.transport.requests import Request

load_dotenv()

# If modifying these scopes, delete the file token.json.
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/calendar.events',
]

# Path is now relative to the project root
TOKEN_PATH = 'token.json'

def get_client_config():
    """Builds auth client config from environment variables."""
    return {
        "web": {
            "client_id": os.environ.get("GOOGLE_CLIENT_ID"),
            "project_id": os.environ.get("GOOGLE_PROJECT_ID"),
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
            "client_secret": os.environ.get("GOOGLE_CLIENT_SECRET"),
            "redirect_uris": ["http://localhost:8000/oauth2callback"]
        }
    }

_flow = None

def get_auth_url():
    """Generates the authorization URL."""
    global _flow
    _flow = Flow.from_client_config(
        get_client_config(),
        scopes=SCOPES,
        redirect_uri="http://localhost:8000/oauth2callback"
    )
    auth_url, _ = _flow.authorization_url(prompt='consent', access_type='offline')
    return auth_url

def save_credentials(code: str):
    """Exchanges auth code for tokens and saves them."""
    global _flow
    if not _flow:
        _flow = Flow.from_client_config(
            get_client_config(),
            scopes=SCOPES,
            redirect_uri="http://localhost:8000/oauth2callback"
        )
        
    _flow.fetch_token(code=code)
    creds = _flow.credentials
    
    with open(TOKEN_PATH, 'w') as token_file:
        token_file.write(creds.to_json())
    return creds

def load_credentials():
    """Loads saved credentials from the token file."""
    creds = None
    if os.path.exists(TOKEN_PATH):
        try:
            creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)
        except Exception as e:
            print(f"Error loading credentials: {e}")
            return None
            
    # If there are no (valid) credentials available, let the user log in.
    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
            with open(TOKEN_PATH, 'w') as token_file:
                token_file.write(creds.to_json())
        except Exception as e:
            print(f"Error refreshing credentials: {e}")
            return None
            
    return creds
