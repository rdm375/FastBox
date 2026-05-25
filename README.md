# FastBox

**A tiny local-first sharing hub for files, chat, posts, media, and search.**

FastBox is a modern, hackable take on the classic PirateBox idea: a self-contained local web app for anonymous file sharing, real-time chat, threaded discussions, media browsing, and full-text search.

It runs as a single FastAPI application file with SQLite and filesystem storage.

No accounts.  
No cloud dependency.  
No frontend build step.  
No complicated deployment.

![FastBox Homepage](static/screenshots/homepage.png)

---

## Badges

![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-powered-009688)
![SQLite](https://img.shields.io/badge/SQLite-FTS5-003B57)
![Coverage](https://img.shields.io/badge/coverage-100%25-brightgreen)
![License](https://img.shields.io/badge/license-Apache%202.0-lightgrey)

---

## What is FastBox?

FastBox gives a local network a lightweight shared space for:

- anonymous file uploads and downloads
- real-time WebSocket chat
- persistent threaded message board posts
- browser-native media previews
- unified full-text search
- simple moderation cleanup tools
- storage statistics

It is designed for classrooms, workshops, hackathons, LANs, events, makerspaces, homelabs, and offline-first experiments.

---

## Why FastBox?

Most collaboration tools assume accounts, cloud connectivity, teams, permissions, and hosted infrastructure.

FastBox assumes something simpler:

> A small group of people on the same network need to share things quickly.

FastBox is intentionally compact. The main application lives in `fastbox.py`, backed by SQLite and local storage, so it is easy to run, inspect, fork, and modify.

---

## Features

### File sharing

- anonymous uploads
- persistent downloads
- UUID stored filenames
- original filename preservation
- upload size limits
- path traversal protection
- mobile-friendly drag-and-drop upload area
- double-click / double-tap file picker

### Chat

- global WebSocket room
- anonymous nicknames
- persisted chat history
- join and leave events
- malformed payload handling
- simple rate-limit hook

### Message board

- create threads
- reply to threads
- Markdown support
- HTML sanitization
- image attachments
- timestamps
- reply counts

### Files and media

- classic uploaded-file list
- gallery view for image previews
- video playback
- audio playback
- PDF embedding
- unsupported media fallback
- media type filtering

### Search

- SQLite FTS5
- unified `/search?q=...` route
- searches uploads, chat, threads, and replies
- result filtering
- highlighted matches
- safe query normalization

### Moderation and operations

- single moderation password
- delete uploads
- delete board threads
- delete chat messages
- delete message board attachments
- storage statistics page
- configuration page
- graceful error pages
- logging
- 100% app test coverage

---

## Installation

```bash
git clone https://github.com/your-org/fastbox.git
cd fastbox

python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows:

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

---

## Quickstart

```bash
python fastbox.py
```

Open:

```text
http://127.0.0.1:8000
```

For LAN access, open the server machine's local IP address from another device:

```text
http://192.168.x.x:8000
```

---

## Screenshots

<table>
<tr>
<td width="50%">

### Gallery
<img src="static/screenshots/files-gallery.png">

</td>
<td width="50%">

### Message Board
<img src="static/screenshots/board.png">

</td>
</tr>

<tr>
<td width="50%">

### Chat
<img src="static/screenshots/chat.png">

</td>
<td width="50%">

### Search
<img src="static/screenshots/search.png">

</td>
</tr>

<tr>
<td width="50%">

### Moderation
<img src="static/screenshots/moderation.png">

</td>
<td width="50%">

### Configuration
<img src="static/screenshots/config.png">

</td>
</tr>

<tr>
<td width="50%">

### Stats
<img src="static/screenshots/stats.png">

</td>
<td width="50%">

### Homepage
<img src="static/screenshots/homepage.png">

</td>
</tr>
</table>

---

## Configuration

FastBox uses environment variables for its small configuration surface.

| Variable | Default | Description |
| --- | --- | --- |
| `HOST` | `0.0.0.0` | Uvicorn bind host |
| `PORT` | `8000` | Uvicorn port |
| `FASTBOX_ADMIN_PASSWORD` | `fastbox` | Moderation password for delete tools |
| `FASTBOX_LOG_LEVEL` | `INFO` | Logging level |

Recommended:

```bash
export FASTBOX_ADMIN_PASSWORD='use-a-long-random-password'
python fastbox.py
```

---

## Architecture

FastBox is intentionally boring.

```text
Browser
  |
  | HTTP + WebSocket
  v
FastAPI app
  |
  |-- SQLite
  |     |-- upload metadata
  |     |-- chat history
  |     |-- board threads
  |     |-- replies
  |     |-- FTS5 search index
  |
  |-- filesystem
        |-- storage/uploads/
        |-- storage/attachments/
```

The app uses:

- **FastAPI** for HTTP and WebSocket routes
- **SQLite** for metadata and full-text search
- **Filesystem storage** for uploaded files and board attachments
- **Browser-native media rendering** for previews and playback
- **Inline HTML helpers** to preserve the single-file architecture

---

## Project structure

```text
fastbox/
├── fastbox.py
├── requirements.txt
├── pytest.ini
├── .coveragerc
├── README.md
├── QUICKSTART.md
├── USER_GUIDE.md
├── COVERAGE_REPORT.txt
├── static/
│   ├── favicon.ico
│   └── screenshots/
├── storage/
│   ├── uploads/
│   └── attachments/
└── tests/
```

Runtime files are created automatically.

---

## Usage examples

### Upload a file

Open the homepage, then:

- drag a file onto the upload region, or
- double-click / double-tap the upload region and choose a file

The file uploads automatically and the recent uploads list refreshes without navigating away.

### Chat

Visit:

```text
/chat
```

Choose a nickname and send messages in the global room.

### Create a board thread

Visit:

```text
/board
```

Create a thread with a nickname, title, Markdown body, and optional image attachment.

### Browse files and media

Visit:

```text
/files
```

Use the view toggle to switch between **List** and **Gallery**.

### Search

Visit:

```text
/search?q=meeting
```

---

## Security model

FastBox is built for trusted local networks.

Implemented protections include:

- filename sanitization
- UUID stored filenames
- path traversal checks
- upload size limits
- image-only board attachments
- Markdown escaping and HTML sanitization
- safe FTS5 query normalization
- graceful error pages
- moderation delete actions behind a single password

FastBox does **not** provide:

- per-user accounts
- roles or permissions
- public internet hardening
- built-in HTTPS
- advanced moderation workflows

---

## Testing

Run the full suite:

```bash
python -m pytest
```

Generate terminal coverage:

```bash
python -m pytest --cov=fastbox --cov-report=term-missing
```

Generate HTML coverage:

```bash
python -m pytest --cov=fastbox --cov-report=html
```

---

## FAQ

### Does FastBox require internet access?

No. Once dependencies are installed, it can run entirely on a local network.

### Does FastBox have user accounts?

No. Normal use is anonymous by design.

### Can moderators delete content?

Yes. Moderation delete tools are protected by a single password.

### Does FastBox transcode media?

No. Media rendering is browser-native.

---

## Roadmap

Possible future improvements:

- optional per-room namespaces
- richer moderation tools
- RSS feeds
- import/export tools
- optional authentication mode
- Docker image
- QR-code LAN join page
- plugin hooks

---

## License

FastBox is licensed under the Apache License 2.0.

See [LICENSE](LICENSE).
