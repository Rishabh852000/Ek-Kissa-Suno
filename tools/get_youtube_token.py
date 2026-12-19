"""Run ONCE on your own computer to get a YouTube refresh token.

1. Google Cloud Console -> new project -> enable "YouTube Data API v3".
2. OAuth consent screen: External, add yourself as a test user, then PUBLISH the app
   ("In production") - test-mode refresh tokens expire after 7 days.
3. Credentials -> Create OAuth client ID -> "Desktop app" -> download JSON as client_secret.json here.
4. python tools/get_youtube_token.py   (a browser opens; pick the channel's Google account)
5. Copy the three printed values into your GitHub Secrets.
"""
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube"]

flow = InstalledAppFlow.from_client_secrets_file("client_secret.json", SCOPES)
creds = flow.run_local_server(port=0, access_type="offline", prompt="consent")
print("\nAdd these as GitHub Secrets:\n")
print("YT_CLIENT_ID     =", creds.client_id)
print("YT_CLIENT_SECRET =", creds.client_secret)
print("YT_REFRESH_TOKEN =", creds.refresh_token)
