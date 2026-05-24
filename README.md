# FastBox

**A tiny local-first sharing hub for files, chat, posts, media, and search.**

FastBox is a modern, hackable take on the classic PirateBox idea: a self-contained local web app for anonymous file sharing, real-time chat, threaded discussions, media browsing, and full-text search.

It runs as a single FastAPI application file with SQLite and filesystem storage.

No accounts.  
No cloud dependency.  
No frontend build step.  
No complicated deployment.

---

## Badges

![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-powered-009688)
![SQLite](https://img.shields.io/badge/SQLite-FTS5-003B57)
![Coverage](https://img.shields.io/badge/coverage-100%25-brightgreen)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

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
│   └── favicon.ico
├── templates/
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

Use the view toggle to switch between **List** and **Gallery**. In Gallery view, filter by:

- images
- video
- audio
- PDFs
- other files

### Search

Visit:

```text
/search?q=meeting
```

Or search by type:

```text
/search?q=notes&type=threads
```

---

## Performance notes

FastBox is designed for small local deployments.

Expected good-fit environments:

- classrooms
- workshops
- small events
- local communities
- homelabs
- temporary networks

FastBox avoids transcoding, background queues, object storage, and external databases. That keeps it lightweight but means large public deployments should add a reverse proxy, monitoring, backups, stronger auth, and rate limiting.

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

For public deployments, use a reverse proxy, HTTPS, stronger authentication, proxy-level upload limits, backups, logging, and monitoring.

---

## Backup

Stop the app, then copy:

```bash
cp fastbox.db fastbox.db.backup
cp -r storage storage.backup
```

For live deployments, prefer filesystem snapshots or stop the process briefly before copying.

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

Enable optional browser-backed E2E tests:

```bash
python -m playwright install chromium
python -m pytest
```

---

## Load testing recommendations

Before larger events, test:

- many small uploads
- uploads near the configured size limit
- 10-50 simultaneous chat clients
- hundreds of board threads and replies
- repeated search queries after indexing many records
- disk growth over time

Suggested tools:

- `hey`
- `wrk`
- `ab`
- Playwright
- small `httpx` scripts

---

## Security testing recommendations

Test:

- path traversal filenames
- empty uploads
- oversized uploads
- duplicate filenames
- XSS payloads in chat and posts
- malformed WebSocket payloads
- bad moderation passwords
- missing files with valid metadata
- unsupported attachment MIME types
- punctuation-heavy search queries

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

### Is FastBox production-ready?

FastBox is stable for trusted LAN use. Public internet deployment requires additional hardening.

---

## Roadmap

Possible future improvements:

- optional per-room namespaces
- richer moderation tools
- RSS feeds
- import/export tools
- automatic search index rebuild
- optional authentication mode
- Docker image
- systemd unit example
- QR-code LAN join page
- theme customization
- plugin hooks

---

## Contributing

FastBox is designed to be easy to understand.

Good first contributions:

- improve accessibility
- add tests for edge cases
- improve documentation
- add deployment examples
- add optional themes
- improve moderation workflows

Before opening a PR:

```bash
python -m pytest
python -m pytest --cov=fastbox --cov-report=term-missing
```

---

## Community

Use GitHub Issues for:

- bug reports
- feature requests
- deployment notes
- screenshots of FastBox running in the wild

If you use FastBox at a workshop, classroom, event, or homelab, share your setup.

---


## Drag-and-drop upload behavior

FastBox uses the standard vanilla JavaScript drag-and-drop pattern: prevent default drag events on the drop area, highlight the target while dragging, read dropped files from `event.dataTransfer.files`, and upload with `FormData`. The same visual pattern is used on the home upload area, board thread attachments, and reply attachments. Double-click / double-tap file picker behavior remains available for mobile and accessibility.


## Accent color theming

FastBox supports lightweight configuration without a full settings subsystem. After signing in through `/admin`, open `/config` to change the maximum general upload size, maximum board attachment size, and accent color. The selected six-digit hex color is stored in SQLite and applied through CSS custom properties across links, borders, focus rings, drop zones, and controls.

You can also set the first-run default with:

```bash
export FASTBOX_ACCENT_COLOR="#50dcff"
```

Only six-digit hex colors such as `#32cd32`, `#50dcff`, or `#ff7850` are accepted.

### Moderation item IDs

The `/moderation` page includes compact preview tables for recent uploads, threads, chat messages, and board attachments. Select one or more rows with the checkboxes, enter the moderation password once, then click **Delete selected items** to batch-delete the selected content. Board attachment rows use the stored attachment filename as the item ID and can be deleted independently of their parent post.

## Admin

FastBox includes a lightweight admin portal at `/admin`. It is intentionally not linked from the public navigation.

Sign in with the configured admin password to access the operational pages from one place:

- **Stats** — storage and database usage
- **Config** — upload limits, board attachment limits, and accent-color settings
- **Moderation** — batch delete uploads, board threads, chat messages, and board attachments
- **Health** — JSON service health check

The default password is `fastbox`. Change it before sharing FastBox on a LAN:

```bash
export FASTBOX_ADMIN_PASSWORD='use-a-long-random-password'
python fastbox.py
```


## License

FastBox is licensed under the Apache License 2.0.

See [LICENSE](LICENSE).
