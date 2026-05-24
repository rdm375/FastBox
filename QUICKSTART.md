# FastBox v1.0 Quickstart

## 1. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
```

## 2. Install dependencies

```bash
python -m pip install -r requirements.txt
```

## 3. Set an admin password

```bash
export FASTBOX_ADMIN_PASSWORD='change-this-password'
```

On PowerShell:

```powershell
$env:FASTBOX_ADMIN_PASSWORD='change-this-password'
```

## 4. Run FastBox

```bash
python fastbox.py
```

Open `http://127.0.0.1:8000`.

## 5. Use the app

- `/` home upload area: drag-and-drop, or double-click / double-tap to pick a file and auto-upload without leaving the home page
- `/files` uploaded file list
- `/media` media browser and filters
- `/chat` real-time anonymous chat
- `/board` threaded message board with drag-and-drop optional image attachments
- `/search?q=term` unified search
- `/stats` storage statistics
- `/config` safe configuration display
- `/admin` delete tools

## 6. Run tests

```bash
python -m pytest
```

## 7. Generate coverage reports

```bash
python -m pytest --cov=fastbox --cov-report=term-missing
python -m pytest --cov=fastbox --cov-report=html
```

Open `htmlcov/index.html` after generating the HTML report.

## Screenshot placeholders

Place screenshots in `static/screenshots/` after testing locally.


## Branding asset

FastBox includes a retro neon `static/favicon.ico` served at `/favicon.ico` for browser tabs, bookmarks, and mobile shortcuts.
