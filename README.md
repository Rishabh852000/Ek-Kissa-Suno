# AutoReels: automated Hindi Shorts, Reels and YouTube videos

Every day, without you touching anything, this project:

1. **Researches** what's trending: Google Trends (India), YouTube trending, Wikipedia's most-read pages, "on this day" history, and Reddit when it's reachable.
2. **Picks the topic** most likely to go viral for your niche (Claude ranks 8 ideas and skips anything made in the last 60 days).
3. **Writes the script** in Hindi or Hinglish, scene by scene, with a hook, title, description, tags, hashtags, Instagram caption and thumbnail text.
4. **Records the voice-over**: a free Microsoft neural Hindi voice, or ElevenLabs.
5. **Finds footage** for every scene from Pexels (free stock video).
6. **Adds captions**: word-by-word Hindi captions that highlight the current word, or English translated captions.
7. **Renders** a 1080×1920 Short/Reel daily and a 1920×1080 long video on Sundays (with thumbnail), plus optional background music.
8. **Posts** to YouTube (Shorts + long) and Instagram Reels.

It runs free on **GitHub Actions** at 6 PM IST daily.

```
research.py ─► script.py ─► voice.py ─► footage.py ─► captions.py ─► render.py ─► uploaders/
 (trends)      (Claude)     (Hindi TTS)  (Pexels)     (.ass subs)    (FFmpeg)     (YouTube, Instagram)
```

---

## Cost per day (approx.)

| Item | Cost |
|---|---|
| Claude (topic research + 1–2 scripts, Opus 5.5) | ~$0.10–0.25 |
| Voice (Edge neural TTS) | free |
| Footage (Pexels) | free |
| GitHub Actions (private repo, ~10–25 min/day) | free tier covers it (2,000 min/month) |

For cheaper runs, set `llm.model` in `config.yaml` to `claude-sonnet-5-5` or `claude-haiku-5-5`.

---

## Setup (one time, about an hour)

### 1. Put the project on GitHub
Create a **private** repository and push this folder to it.

### 2. Get the keys and add them as GitHub Secrets
Repository → **Settings → Secrets and variables → Actions → New repository secret**.

| Secret | Where to get it |
|---|---|
| `ANTHROPIC_API_KEY` | [platform.claude.com](https://platform.claude.com) → API keys (add some credits) |
| `PEXELS_API_KEY` | [pexels.com/api](https://www.pexels.com/api/) (free) |
| `YOUTUBE_API_KEY` | *optional*: Google Cloud → Credentials → API key (adds YouTube trending to research) |
| `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN` | see step 3 |
| `IG_USER_ID`, `IG_ACCESS_TOKEN` | see step 4 |
| `ELEVENLABS_API_KEY` | *optional*, only if `voice.provider: elevenlabs` |

### 3. YouTube
1. [Google Cloud Console](https://console.cloud.google.com/) → new project → enable **YouTube Data API v3**.
2. **OAuth consent screen** → External → add your email as a test user → **Publish app** (in testing mode the token expires every 7 days).
3. **Credentials → Create OAuth client ID → Desktop app** → download the JSON as `client_secret.json` into this folder.
4. Run on your PC:
   ```powershell
   pip install -r requirements.txt
   ```
   ```powershell
   python tools/get_youtube_token.py
   ```
   Log in with the channel's Google account, then copy the three printed values into GitHub Secrets.
5. ⚠️ **Important:** videos uploaded through the API by a new, unaudited Google Cloud project are **locked to private**. Submit the free [YouTube API Services audit form](https://support.google.com/youtube/contact/yt_api_form). Approval usually takes a few days to weeks. Until then, videos still upload, and you can make them public by hand in YouTube Studio.
6. The daily quota (10,000 units) allows about 6 uploads per day, which is plenty here.

### 4. Instagram Reels
1. Switch your Instagram to a **Professional (Creator or Business)** account and link it to a **Facebook Page**.
2. [developers.facebook.com](https://developers.facebook.com/) → Create App (Business type) → add **Instagram Graph API**.
3. Generate a token with `instagram_basic`, `instagram_content_publish`, `pages_show_list`, `pages_read_engagement`. Your own account works in development mode, so no app review is needed.
4. Best option: in **Meta Business Settings → System users**, create a system user, assign it the app and the Page, and generate a **never-expiring** token. (A normal long-lived user token expires after 60 days.)
5. `IG_USER_ID`: Graph API Explorer → `GET /me/accounts?fields=instagram_business_account` → use the `instagram_business_account.id`.

### 5. Customize `config.yaml`
Channel name, niche, voice (male `hi-IN-MadhurNeural` / female `hi-IN-SwaraNeural`), caption mode (`hindi` / `english` / `none`), long-video days, privacy, and so on.

Optional: put **royalty-free** music (`.mp3`, e.g. from the YouTube Audio Library) in `assets/music/`. Never use copyrighted songs: Instagram mutes them and YouTube issues claims.

### 6. Test, then go live
- GitHub → **Actions → Daily videos → Run workflow** with **"Render only, don't post"** ticked. Download the videos from the run's **Artifacts** and watch them.
- To review every video before it goes out, set `publish.auto_post: false` (or `youtube.privacy: private`) and publish from YouTube Studio yourself.
- When you're happy, leave it alone: it runs daily at 18:00 IST (edit `cron` in `.github/workflows/daily.yml`).

---

## Run on your own PC

```powershell
pip install -r requirements.txt
```
Copy `.env.example` to `.env` and fill in the keys. You also need FFmpeg on your PATH. Then:

```powershell
python main.py --demo
```
renders a sample Short with no keys needed, to test voice, captions and FFmpeg.

```powershell
python main.py --research-only
```
shows today's ranked ideas.

```powershell
python main.py --no-upload --kind both
```
makes a Short and a long video without posting them.

Output goes to `output/<date>/` (video, thumbnail, and the script JSON with the fact sources).

---

## Good to know

- **YouTube monetization:** YouTube's "inauthentic content" policy demonetizes channels whose videos are mass-produced and repetitive. Keep topics varied, vary the voice and music, check the `sources` in each `script_*.json`, and occasionally add your own touch. Reviewing videos before posting (`auto_post: false`) is the safest way to start.
- **Accuracy:** the script prompt only allows well-documented facts and lists sources for each video, but AI can still be wrong. Spot-check, especially numbers.
- **Instagram limit:** 50 API posts per 24 hours (you use 1).
- **TikTok** is left out for now. The design supports adding `uploaders/tiktok.py` later (TikTok's Content Posting API keeps posts private until TikTok approves your app).
- **Reddit** blocks most cloud servers, so that source is usually skipped on GitHub Actions. The other sources are enough.
