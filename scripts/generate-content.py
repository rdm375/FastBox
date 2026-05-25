#!/usr/bin/env python3
"""
FastBox Demo Content Generator
------------------------------

Seeds a FastBox v1.0 database with realistic demo content for screenshots.

This script is adapted to the current FastBox schema:

uploads:
  id, original_filename, stored_filename, content_type, size_bytes, uploaded_at

chat_messages:
  id, nickname, message, kind, created_at

board_threads:
  id, title, nickname, body_markdown, body_html,
  attachment_filename, attachment_original_filename,
  attachment_content_type, created_at

board_replies:
  id, thread_id, nickname, body_markdown, body_html,
  attachment_filename, attachment_original_filename,
  attachment_content_type, created_at

search_index:
  source_type, source_id, title, body, nickname, created_at

Usage:
    ./generate-content.py

Optional:
    FASTBOX_DB=fastbox.db ./generate-content.py
    FASTBOX_CLEAR_DEMO=1 ./generate-content.py
"""

from __future__ import annotations

import base64
import html
import os
import random
import sqlite3
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path


DB_PATH = os.getenv("FASTBOX_DB", "fastbox.db")
CLEAR_DEMO = os.getenv("FASTBOX_CLEAR_DEMO", "0") == "1"

UPLOAD_DIR = Path("storage/uploads")
ATTACHMENT_DIR = Path("storage/attachments")

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
ATTACHMENT_DIR.mkdir(parents=True, exist_ok=True)

DEMO_PREFIX = "demo-"

# Valid tiny PNG image, useful for real browser previews.
TINY_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAIAAAAlC+aJAAAAZUlEQVR4nO3PQQ0AIBDAMMC/"
    "5+ONAvZoFSzZnZ3NvQc8G4E5AnME5gjMEZgjMEeAwByBOQJzBOYIzBGYIzBHYI7AHIE5AnME"
    "5gjMEZgjMEeAwByBOYJzBOYIzBGYIzBHYI7AHIE5AnMEZgjMEXgBJqoCqM5WhLQAAAAASUVORK5CYII="
)

DEMO_PDF = b"""%PDF-1.4
1 0 obj
<< /Type /Catalog /Pages 2 0 R >>
endobj
2 0 obj
<< /Type /Pages /Kids [3 0 R] /Count 1 >>
endobj
3 0 obj
<< /Type /Page /Parent 2 0 R /MediaBox [0 0 300 180] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>
endobj
4 0 obj
<< /Length 67 >>
stream
BT /F1 18 Tf 36 110 Td (FastBox Demo PDF) Tj 0 -28 Td (Local-first sharing hub) Tj ET
endstream
endobj
5 0 obj
<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>
endobj
xref
0 6
0000000000 65535 f 
0000000009 00000 n 
0000000058 00000 n 
0000000115 00000 n 
0000000255 00000 n 
0000000372 00000 n 
trailer
<< /Root 1 0 R /Size 6 >>
startxref
442
%%EOF
"""

NICKNAMES = [
    "bytepirate",
    "lanwizard",
    "packetcat",
    "retrobyte",
    "nodeghost",
    "meshfox",
    "devnull",
    "localghost",
    "circuitmonk",
    "pixelmancer",
]

UPLOADS = [
    ("workshop_notes.pdf", "application/pdf", DEMO_PDF),
    ("lan_party_schedule.png", "image/png", TINY_PNG),
    ("fastbox_demo.zip", "application/zip", b"Demo ZIP placeholder for screenshots.\n"),
    ("retro_wallpaper.png", "image/png", TINY_PNG),
    ("network_map.pdf", "application/pdf", DEMO_PDF),
    ("meeting_recording.mp4", "video/mp4", b"Demo MP4 placeholder. Replace with a real clip for playback.\n"),
    ("ambient_mix.mp3", "audio/mpeg", b"Demo MP3 placeholder. Replace with real audio for playback.\n"),
    ("slides_final_v2.pdf", "application/pdf", DEMO_PDF),
    ("hackathon_rules.txt", "text/plain", b"FastBox Hackathon Rules\n\nShare kindly. Build locally. Have fun.\n"),
    ("sticker_sheet.png", "image/png", TINY_PNG),
]

THREADS = [
    (
        "Workshop Notes Thread",
        "This is a great place to collect notes from the workshop.\n\nTry **Markdown**, `code`, and shared screenshots.",
    ),
    (
        "Favorite Local-First Tools",
        "What are your favorite self-hosted or local-first tools?\n\n- SQLite\n- Syncthing\n- FastAPI\n- Tailscale",
    ),
    (
        "Share Your Homelab Photos",
        "Post photos of your setup, racks, Raspberry Pi boards, or network diagrams.",
    ),
    (
        "FastBox Feature Ideas",
        "Ideas for FastBox v1.1:\n\n1. QR-code join page\n2. Theme presets\n3. Export/import tools",
    ),
    (
        "Offline Collaboration Workflows",
        "How would you use FastBox during workshops, field work, classrooms, or events without reliable internet?",
    ),
    (
        "Raspberry Pi Setup Tips",
        "Anyone running FastBox on a Raspberry Pi? Share startup scripts, UFW rules, and storage tips.",
    ),
]

REPLIES = [
    "This worked great on my laptop during the demo.",
    "The gallery view makes uploaded screenshots easy to browse.",
    "I like that search covers uploads, chat, and board posts.",
    "A QR-code join page would be perfect for workshops.",
    "Testing a reply with **bold text** and `inline code`.",
    "The single-file architecture makes it easy to hack on.",
]

CHAT_MESSAGES = [
    ("system", "Welcome to FastBox.", "system"),
    ("bytepirate", "Upload complete.", "message"),
    ("lanwizard", "Check the new PDF in gallery view.", "message"),
    ("packetcat", "This UI looks surprisingly good on mobile.", "message"),
    ("retrobyte", "Search is working nicely.", "message"),
    ("nodeghost", "Who uploaded the LAN party flyer?", "message"),
    ("meshfox", "Testing drag and drop.", "message"),
    ("devnull", "Gallery mode is much cleaner.", "message"),
    ("localghost", "SQLite FTS5 is fast.", "message"),
]


def now_minus(days: int = 14) -> str:
    delta = timedelta(
        days=random.randint(0, days),
        hours=random.randint(0, 23),
        minutes=random.randint(0, 59),
        seconds=random.randint(0, 59),
    )
    return (datetime.now(UTC) - delta).isoformat()


def connect() -> sqlite3.Connection:
    return sqlite3.connect(DB_PATH)


def table_exists(conn: sqlite3.Connection, table: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",
        (table,),
    ).fetchone()
    return row is not None


def markdown_to_html(markdown_text: str) -> str:
    """Small demo-only Markdown renderer for seeded content."""
    escaped = html.escape(markdown_text)
    escaped = escaped.replace("**", "<strong>", 1).replace("**", "</strong>", 1)
    escaped = escaped.replace("`", "<code>", 1).replace("`", "</code>", 1)
    paragraphs = [p.strip() for p in escaped.split("\n\n") if p.strip()]
    return "".join(f"<p>{p.replace(chr(10), '<br>')}</p>" for p in paragraphs)


def write_file(path: Path, data: bytes) -> int:
    path.write_bytes(data)
    return path.stat().st_size


def clear_demo_rows(conn: sqlite3.Connection) -> None:
    """Remove prior demo rows/files generated by this script."""
    if not CLEAR_DEMO:
        return

    print("Clearing previous demo content...")

    if table_exists(conn, "uploads"):
        for (stored_filename,) in conn.execute(
            "SELECT stored_filename FROM uploads WHERE id LIKE ?",
            (f"{DEMO_PREFIX}%",),
        ):
            if stored_filename:
                (UPLOAD_DIR / stored_filename).unlink(missing_ok=True)
        conn.execute("DELETE FROM uploads WHERE id LIKE ?", (f"{DEMO_PREFIX}%",))

    if table_exists(conn, "board_threads"):
        for row in conn.execute(
            "SELECT attachment_filename FROM board_threads WHERE id LIKE ?",
            (f"{DEMO_PREFIX}%",),
        ):
            if row[0]:
                (ATTACHMENT_DIR / row[0]).unlink(missing_ok=True)
        conn.execute("DELETE FROM board_threads WHERE id LIKE ?", (f"{DEMO_PREFIX}%",))

    if table_exists(conn, "board_replies"):
        for row in conn.execute(
            "SELECT attachment_filename FROM board_replies WHERE id LIKE ?",
            (f"{DEMO_PREFIX}%",),
        ):
            if row[0]:
                (ATTACHMENT_DIR / row[0]).unlink(missing_ok=True)
        conn.execute("DELETE FROM board_replies WHERE id LIKE ?", (f"{DEMO_PREFIX}%",))

    if table_exists(conn, "chat_messages"):
        conn.execute("DELETE FROM chat_messages WHERE id LIKE ?", (f"{DEMO_PREFIX}%",))

    if table_exists(conn, "search_index"):
        conn.execute("DELETE FROM search_index WHERE source_id LIKE ?", (f"{DEMO_PREFIX}%",))

    conn.commit()


def index_row(
    conn: sqlite3.Connection,
    source_type: str,
    source_id: str,
    title: str,
    body: str,
    nickname: str,
    created_at: str,
) -> None:
    if not table_exists(conn, "search_index"):
        return

    conn.execute(
        """
        INSERT INTO search_index (
            source_type,
            source_id,
            title,
            body,
            nickname,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (source_type, source_id, title, body, nickname, created_at),
    )


def seed_uploads(conn: sqlite3.Connection) -> None:
    print("Generating uploads...")

    if not table_exists(conn, "uploads"):
        print("Skipping uploads; uploads table not found.")
        return

    for original_filename, content_type, data in UPLOADS:
        item_id = f"{DEMO_PREFIX}{uuid.uuid4()}"
        suffix = Path(original_filename).suffix
        stored_filename = f"{item_id}{suffix}"
        size = write_file(UPLOAD_DIR / stored_filename, data)
        uploaded_at = now_minus()

        conn.execute(
            """
            INSERT INTO uploads (
                id,
                original_filename,
                stored_filename,
                content_type,
                size_bytes,
                uploaded_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (item_id, original_filename, stored_filename, content_type, size, uploaded_at),
        )

        index_row(
            conn,
            "upload",
            item_id,
            original_filename,
            f"{original_filename} {content_type}",
            "anonymous",
            uploaded_at,
        )

    conn.commit()


def seed_chat(conn: sqlite3.Connection) -> None:
    print("Generating chat messages...")

    if not table_exists(conn, "chat_messages"):
        print("Skipping chat; chat_messages table not found.")
        return

    for nickname, message, kind in CHAT_MESSAGES:
        created_at = now_minus()
        item_id = f"{DEMO_PREFIX}{uuid.uuid4()}"

        conn.execute(
            """
            INSERT INTO chat_messages (
                id,
                nickname,
                message,
                kind,
                created_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (item_id, nickname, message, kind, created_at),
        )

        index_row(conn, "chat", item_id, "Chat message", message, nickname, created_at)

    conn.commit()


def seed_board(conn: sqlite3.Connection) -> None:
    print("Generating board threads and replies...")

    if not table_exists(conn, "board_threads"):
        print("Skipping board; board_threads table not found.")
        return

    created_thread_ids: list[str] = []

    for title, body_markdown in THREADS:
        item_id = f"{DEMO_PREFIX}{uuid.uuid4()}"
        nickname = random.choice(NICKNAMES)
        created_at = now_minus()
        attachment_filename = None
        attachment_original_filename = None
        attachment_content_type = None

        if random.random() > 0.45:
            attachment_original_filename = "demo-board-image.png"
            attachment_filename = f"{item_id}.png"
            attachment_content_type = "image/png"
            write_file(ATTACHMENT_DIR / attachment_filename, TINY_PNG)

        conn.execute(
            """
            INSERT INTO board_threads (
                id,
                title,
                nickname,
                body_markdown,
                body_html,
                attachment_filename,
                attachment_original_filename,
                attachment_content_type,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                item_id,
                title,
                nickname,
                body_markdown,
                markdown_to_html(body_markdown),
                attachment_filename,
                attachment_original_filename,
                attachment_content_type,
                created_at,
            ),
        )

        index_row(conn, "thread", item_id, title, body_markdown, nickname, created_at)
        created_thread_ids.append(item_id)

    if table_exists(conn, "board_replies"):
        for thread_id in created_thread_ids:
            for _ in range(random.randint(1, 4)):
                reply_id = f"{DEMO_PREFIX}{uuid.uuid4()}"
                nickname = random.choice(NICKNAMES)
                body_markdown = random.choice(REPLIES)
                created_at = now_minus()
                attachment_filename = None
                attachment_original_filename = None
                attachment_content_type = None

                if random.random() > 0.8:
                    attachment_original_filename = "demo-reply-image.png"
                    attachment_filename = f"{reply_id}.png"
                    attachment_content_type = "image/png"
                    write_file(ATTACHMENT_DIR / attachment_filename, TINY_PNG)

                conn.execute(
                    """
                    INSERT INTO board_replies (
                        id,
                        thread_id,
                        nickname,
                        body_markdown,
                        body_html,
                        attachment_filename,
                        attachment_original_filename,
                        attachment_content_type,
                        created_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        reply_id,
                        thread_id,
                        nickname,
                        body_markdown,
                        markdown_to_html(body_markdown),
                        attachment_filename,
                        attachment_original_filename,
                        attachment_content_type,
                        created_at,
                    ),
                )

                index_row(conn, "reply", reply_id, "Board reply", body_markdown, nickname, created_at)

    conn.commit()


def main() -> None:
    print(f"Using database: {DB_PATH}")

    if not Path(DB_PATH).exists():
        print("ERROR: fastbox.db not found.")
        print("Start FastBox once before running this script.")
        raise SystemExit(1)

    with connect() as conn:
        clear_demo_rows(conn)
        seed_uploads(conn)
        seed_chat(conn)
        seed_board(conn)

    print()
    print("Fake content generation complete.")
    print()
    print("Suggested screenshot pages:")
    print("  /")
    print("  /files")
    print("  /board")
    print("  /chat")
    print("  /admin")
    print()
    print("Tip: re-run with FASTBOX_CLEAR_DEMO=1 to remove previous demo rows first.")


if __name__ == "__main__":
    main()
