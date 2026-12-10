# Clipkit
Personal mobile-friendly web app using Groq-hosted Whisper Large V3 and Qwen 3.8 27B. No local model weights required. Free tier depends on your Groq account limits.

## Run on Windows / Mac / Linux
1. Install Python 3.10+ and FFmpeg (ensure ffmpeg and ffprobe are on PATH). Install a supported JavaScript runtime such as Deno for YouTube extraction if yt-dlp requires it.
2. Run `python -m pip install -r requirements.txt`.
3. Run `python app.py` and open http://localhost:7860. Enter a key from https://console.groq.com/keys in the app, or set GROQ_API_KEY in the server environment before starting.
4. On a phone on the same trusted Wi-Fi, open http://YOUR_COMPUTER_LAN_IP:7860 (allow the port through the firewall only on the private network).

## Cloud / no PC running
The included Dockerfile can be deployed to a private, authenticated HTTPS container host. Set GROQ_API_KEY and SECRET_KEY as server-side secrets. This is a single-process prototype; do not expose it publicly without host-level authentication, upload/rate limits, isolated downloader networking and storage cleanup. Free container hosting is not guaranteed and may sleep or limit job duration. Groq only hosts AI inference, not this app or its media processing. No deployment is provisioned in this package.

## Mobile share
On a compatible Android Chrome browser, install the PWA from its HTTPS address; the manifest registers URL/text share targets. Direct sharing is not supported on iOS in this web MVP; use paste/import. A native iOS Share Extension would be a separate build. HTTPS is needed for install/share on mobile. Local HTTP still supports paste/upload. Share-target behavior requires testing on your device.

## Workflow
Import an authorised public link or local audio/video, select language and output, enable Islamic terminology if desired and process. Download MP4 (or M4A for audio-only inputs), raw SRT and translated/cleaned SRT. Arabic and English separate files are supported. Files are stored on the server until manually deleted from jobs/; job metadata is in memory and is lost on restart. This MVP does not implement persistent history, trimming, subtitle editor, billing controls or native mobile binaries. 300 MB upload and 60 minute media limits; long jobs may encounter provider limits. Translation preserves original segment IDs and timestamps, but does not enforce subtitle reading speed or line length. Review religious quotations before publishing. Remote media extraction is best-effort; private/restricted links and platform changes may fail. Only process content you have permission to download. Upload fallback available. Audio and transcript text are sent to Groq; no key is stored in browser storage. If hosted, trust the host with media and credentials.

## Telegram links
Supported hosts: t.me, telegram.me, telegram.dog. Paste a public post URL such as `https://t.me/channel/123`; the app reads Telegram's public embed page and pulls the direct media URL for that post, so no bot token or API credentials are needed. Only public channel posts work: private `/c/` links, invite links (`t.me/+...`), secret groups, polls, text-only posts and albums (only one item is retrieved) are not supported. Telegram CDN links are time-limited, so the download happens immediately after resolution. Telegram is not transcoded differently from other sources and the same 300 MB / 60 minute limits apply.

## Docker locally
`docker build -t clip-studio .`
`docker run --rm -p 7860:7860 -v clip-jobs:/app/jobs -e GROQ_API_KEY=gsk_... clip-studio`

## Hosting it with GitHub
GitHub Pages only serves static files, so it cannot run this Flask app. The two GitHub-native options are:

- **Container image** — the `docker` workflow builds on every push to `main` and publishes to `ghcr.io/saqifmohammed/clipkit` (tags: `main`, `sha-<commit>`, and `v*` on release tags). Pull it on any Docker host: `docker run --rm -p 7860:7860 -v clip-jobs:/app/jobs -e GROQ_API_KEY=gsk_... ghcr.io/saqifmohammed/clipkit:main`. Packages are private by default; make the package public in GitHub settings if you want anonymous pulls.
- **Codespaces** — open the repo in a Codespace and `.devcontainer` builds the image, installs FFmpeg and starts the app on the forwarded port 7860. Add `GROQ_API_KEY` under *Settings → Codespaces → Secrets* so the key never lives in the repo. A Codespace stops when idle, so this is a personal/private way to reach the app from a phone browser, not permanent hosting.

## Public URL (Render)
`render.yaml` deploys the same Dockerfile as a Render web service:

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/saqifmohammed/Clipkit)

Render asks for the values marked `sync: false` — `GROQ_API_KEY` and `APP_PASSWORD`. The free plan gives `https://clipkit-xxxx.onrender.com` with HTTPS, 512 MB RAM and a sleep after ~15 idle minutes (the next visit takes 30-60 s to wake). There is no persistent disk, so `jobs/` is wiped on every deploy or restart; download files before the service sleeps.

Anyone holding the URL can use the app, so set `APP_PASSWORD` before sharing it. Without that variable the app is completely open. For heavier use, move to a paid instance with a disk mounted at `/app/jobs` and a larger memory limit, since H.264 encoding is the memory-hungry step.

## Environment variables

| Variable | Purpose |
|---|---|
| `GROQ_API_KEY` | Enables processing without the key field in the UI. |
| `APP_PASSWORD` | Optional access password. Unset = no authentication. |
| `SECRET_KEY` | Flask session signing key; auto-generated and stored in `jobs/.secret` if absent. |
| `DATA_DIR` | Where job folders live. Defaults to `jobs`. |
| `GROQ_CHAT_MODEL` | Pin the translation model instead of auto-selecting. |
| `MAX_HEIGHT` | Downscale output video to at most this height (e.g. `720`). Default `0` keeps the source resolution. |
| `X264_PRESET` | libx264 preset. Default `fast`; `veryfast` lowers memory use on small instances. |
| `PORT` | Listen port, default `7860`. |

## Tests
`python -m unittest test_app.py`
Live Groq and social-platform retrieval require your key and network access and were not tested during generation.
