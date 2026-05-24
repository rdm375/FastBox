from __future__ import annotations

from io import BytesIO
from pathlib import Path

import pytest
from fastapi import UploadFile


def test_markdown_rendering(isolated_fastbox):
    html = isolated_fastbox.render_safe_markdown("# Title\n\nHello **bold** and *italic* with `code`.")
    assert "<h1>Title</h1>" in html
    assert "<strong>bold</strong>" in html
    assert "<em>italic</em>" in html
    assert "<code>code</code>" in html


def test_html_sanitization_prevents_xss(isolated_fastbox):
    rendered = isolated_fastbox.render_safe_markdown("<script>alert(1)</script> **ok** <img src=x onerror=alert(1)>")
    assert "<script" not in rendered
    assert "onerror" not in rendered
    assert "&lt;img" in rendered
    assert "<strong>ok</strong>" in rendered


def test_thread_creation(isolated_fastbox):
    isolated_fastbox.init_db()
    thread = isolated_fastbox.create_thread(title="Hello", nickname="Ada", body="First **post**")
    stored = isolated_fastbox.get_thread(thread["id"])
    assert stored is not None
    assert stored["title"] == "Hello"
    assert "<strong>post</strong>" in stored["body_html"]


def test_reply_creation(isolated_fastbox):
    isolated_fastbox.init_db()
    thread = isolated_fastbox.create_thread(title="Hello", nickname="Ada", body="First")
    reply = isolated_fastbox.create_reply(thread_id=thread["id"], nickname="Grace", body="Reply")
    replies = isolated_fastbox.list_replies(thread["id"])
    assert replies[0]["id"] == reply["id"]
    assert replies[0]["nickname"] == "Grace"


def test_reply_creation_requires_existing_thread(isolated_fastbox):
    isolated_fastbox.init_db()
    with pytest.raises(ValueError):
        isolated_fastbox.create_reply(thread_id="missing", nickname="Anon", body="Nope")


@pytest.mark.asyncio
async def test_attachment_handling(isolated_fastbox):
    isolated_fastbox.ensure_directories()
    upload = UploadFile(filename="picture.png", file=BytesIO(b"png-data"), headers={"content-type": "image/png"})
    saved = await isolated_fastbox.save_optional_attachment(upload)
    assert saved is not None
    assert saved["original_filename"] == "picture.png"
    assert (isolated_fastbox.ATTACHMENTS_DIR / saved["stored_filename"]).exists()


@pytest.mark.asyncio
async def test_attachment_rejects_non_images(isolated_fastbox):
    isolated_fastbox.ensure_directories()
    upload = UploadFile(filename="notes.txt", file=BytesIO(b"hello"), headers={"content-type": "text/plain"})
    with pytest.raises(Exception):
        await isolated_fastbox.save_optional_attachment(upload)


def test_board_validation_rules(isolated_fastbox):
    with pytest.raises(ValueError):
        isolated_fastbox.validate_thread_title("")
    with pytest.raises(ValueError):
        isolated_fastbox.validate_post_body("  ")
    assert len(isolated_fastbox.validate_thread_title("x" * 500)) == isolated_fastbox.MAX_THREAD_TITLE_CHARS
