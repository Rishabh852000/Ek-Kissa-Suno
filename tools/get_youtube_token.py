"""Connect the YouTube channel. Run ONCE on your own computer: python tools/get_youtube_token.py

Before that, in Google Cloud Console: new project -> enable "YouTube Data API v3" -> OAuth consent screen
(External, then "Publish app": test-mode logins expire after 7 days) -> create an OAuth client of type
"Desktop app" -> download its JSON (leaving it in Downloads is fine).
A browser opens for the login. The keys are saved in .env and are never shown on screen.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube"]


def find_client() -> Path:
    found = [*ROOT.glob("client_secret*.json"), *(Path.home() / "Downloads").glob("client_secret*.json")]
    if not found:
        raise SystemExit("No client_secret JSON in Downloads yet. Create the 'Desktop app' OAuth client and press Download JSON.")
    return max(found, key=lambda p: p.stat().st_mtime)


def save_env(path: Path, values: dict[str, str]) -> None:
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    for key, value in values.items():
        line = f"{key}={value}"
        text, n = re.subn(rf"(?m)^{key}=.*$", lambda _: line, text)
        if not n:
            text = text.rstrip("\n") + f"\n{line}\n"
    path.write_text(text, encoding="utf-8")


def main() -> None:
    import truststore   # use the Windows certificate store: antivirus web scanning breaks Python's own list

    truststore.inject_into_ssl()
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

    flow = InstalledAppFlow.from_client_secrets_file(str(find_client()), SCOPES)
    creds = flow.run_local_server(port=0, access_type="offline", prompt="consent")
    save_env(ROOT / ".env", {"YT_CLIENT_ID": creds.client_id, "YT_CLIENT_SECRET": creds.client_secret, "YT_REFRESH_TOKEN": creds.refresh_token})
    print("Saved in .env.")
    items = build("youtube", "v3", credentials=creds, cache_discovery=False).channels().list(part="snippet", mine=True).execute().get("items", [])
    print("Connected channel:", items[0]["snippet"]["title"] if items else "NONE - this Google account has no channel; run again and pick the right one")


if __name__ == "__main__":
    main()
