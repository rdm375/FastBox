from __future__ import annotations

from pathlib import Path


def sample_upload(**overrides):
    item = {
        "id": "abc123",
        "original_filename": "photo.png",
        "stored_filename": "abc123.png",
        "content_type": "application/octet-stream",
        "size_bytes": 128,
        "uploaded_at": "2026-01-01T00:00:00+00:00",
        "display_size": "128 B",
    }
    item.update(overrides)
    return item


def test_detect_mime_type_prefers_filename(isolated_fastbox):
    assert isolated_fastbox.detect_mime_type("clip.mp4", content_type="application/octet-stream") == "video/mp4"
    assert isolated_fastbox.detect_mime_type("unknown.bin") == "application/octet-stream"


def test_media_classification(isolated_fastbox):
    assert isolated_fastbox.classify_media_type("image/png") == "image"
    assert isolated_fastbox.classify_media_type("video/webm") == "video"
    assert isolated_fastbox.classify_media_type("audio/mpeg") == "audio"
    assert isolated_fastbox.classify_media_type("application/pdf") == "pdf"
    assert isolated_fastbox.classify_media_type("text/plain") == "other"


def test_thumbnail_logic(isolated_fastbox):
    assert isolated_fastbox.should_generate_thumbnail("image", "image/png", 100) is True
    assert isolated_fastbox.should_generate_thumbnail("video", "video/mp4", 100) is False
    assert isolated_fastbox.should_generate_thumbnail("image", "image/svg+xml", 100) is False


def test_build_media_item_adds_preview_metadata(isolated_fastbox):
    isolated_fastbox.ensure_directories()
    item = isolated_fastbox.build_media_item(sample_upload())
    assert item["media_kind"] == "image"
    assert item["mime_type"] == "image/png"
    assert item["detail_url"] == "/media/abc123"
    assert item["thumbnail_url"] == "/download/abc123"


def test_render_media_preview_helpers(isolated_fastbox):
    image = isolated_fastbox.build_media_item(sample_upload())
    video = isolated_fastbox.build_media_item(sample_upload(original_filename="movie.mp4", stored_filename="abc123.mp4"))
    audio = isolated_fastbox.build_media_item(sample_upload(original_filename="sound.mp3", stored_filename="abc123.mp3"))
    pdf = isolated_fastbox.build_media_item(sample_upload(original_filename="doc.pdf", stored_filename="abc123.pdf"))
    other = isolated_fastbox.build_media_item(sample_upload(original_filename="notes.txt", stored_filename="abc123.txt"))
    assert "<img" in isolated_fastbox.render_media_preview(image)
    assert "<video" in isolated_fastbox.render_media_preview(video)
    assert "<audio" in isolated_fastbox.render_media_preview(audio)
    assert "<iframe" in isolated_fastbox.render_media_preview(pdf)
    assert "No browser-native preview" in isolated_fastbox.render_media_preview(other)
