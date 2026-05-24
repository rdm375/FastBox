from __future__ import annotations

import sqlite3
from contextlib import closing


def test_init_db_creates_database_and_tables(isolated_fastbox):
    isolated_fastbox.init_db()

    assert isolated_fastbox.DATABASE_PATH.exists()
    with closing(sqlite3.connect(isolated_fastbox.DATABASE_PATH)) as connection:
        tables = {
            row[0]
            for row in connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
        }
        version = connection.execute(
            "SELECT value FROM app_metadata WHERE key = 'version'"
        ).fetchone()[0]

    assert "app_metadata" in tables
    assert "uploads" in tables
    assert version == isolated_fastbox.APP_VERSION


def test_insert_upload_metadata_and_list_uploads(isolated_fastbox):
    isolated_fastbox.init_db()
    isolated_fastbox.insert_upload_metadata(
        upload_id="123",
        original_filename="hello.txt",
        stored_filename="abc.txt",
        content_type="text/plain",
        size_bytes=11,
        uploaded_at="2026-05-17T12:00:00+00:00",
    )

    uploads = isolated_fastbox.list_uploads()
    assert len(uploads) == 1
    assert uploads[0]["id"] == "123"
    assert uploads[0]["original_filename"] == "hello.txt"
    assert uploads[0]["display_size"] == "11 B"


def test_get_upload_returns_none_for_missing_upload(isolated_fastbox):
    isolated_fastbox.init_db()
    assert isolated_fastbox.get_upload("missing") is None
