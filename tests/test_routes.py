from __future__ import annotations


def test_homepage_renders_upload_ui(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "FastBox" in response.text
    assert "Upload a file" in response.text
    assert "Recent uploads" in response.text
    assert "dropzone" in response.text
    assert "double-click / double-tap" in response.text
    assert 'button type="submit"' not in response.text
    assert "Upload starts automatically" in response.text
    assert "keeps you on this page" in response.text
    assert "recent-uploads" in response.text
    assert "Open global chat" not in response.text


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_upload_endpoint_stores_file(client, isolated_fastbox):
    response = client.post(
        "/upload",
        files={"file": ("hello.txt", b"hello world", "text/plain")},
        follow_redirects=False,
    )
    assert response.status_code == 200
    assert response.json()["original_filename"] == "hello.txt"

    uploads = isolated_fastbox.list_uploads()
    assert len(uploads) == 1
    assert uploads[0]["original_filename"] == "hello.txt"
    stored = isolated_fastbox.UPLOADS_DIR / uploads[0]["stored_filename"]
    assert stored.read_bytes() == b"hello world"


def test_files_page_lists_upload(client):
    client.post("/upload", files={"file": ("notes.txt", b"notes", "text/plain")})
    response = client.get("/files")
    assert response.status_code == 200
    assert "notes.txt" in response.text
    assert "5 B" in response.text


def test_files_partial_returns_recent_uploads_fragment(client):
    client.post("/upload", files={"file": ("fragment.txt", b"fragment", "text/plain")})
    response = client.get("/files?partial=1")
    assert response.status_code == 200
    assert "fragment.txt" in response.text
    assert "<html" not in response.text.lower()


def test_download_endpoint_returns_file(client, isolated_fastbox):
    client.post("/upload", files={"file": ("download.txt", b"download me", "text/plain")})
    upload_id = isolated_fastbox.list_uploads()[0]["id"]

    response = client.get(f"/download/{upload_id}")
    assert response.status_code == 200
    assert response.content == b"download me"
    assert "download.txt" in response.headers["content-disposition"]


def test_download_missing_upload_returns_404(client):
    response = client.get("/download/not-a-real-id")
    assert response.status_code == 404


def test_download_missing_file_returns_404(client, isolated_fastbox):
    client.post("/upload", files={"file": ("gone.txt", b"gone", "text/plain")})
    upload = isolated_fastbox.list_uploads()[0]
    (isolated_fastbox.UPLOADS_DIR / upload["stored_filename"]).unlink()

    response = client.get(f"/download/{upload['id']}")
    assert response.status_code == 404


def test_invalid_upload_handling(client):
    response = client.post("/upload", files={"file": (".", b"data", "text/plain")})
    assert response.status_code == 400


def test_empty_upload_rejected(client):
    response = client.post("/upload", files={"file": ("empty.txt", b"", "text/plain")})
    assert response.status_code == 400


def test_large_file_rejection(client, isolated_fastbox, monkeypatch):
    monkeypatch.setattr(isolated_fastbox, "MAX_UPLOAD_BYTES", 4)
    response = client.post("/upload", files={"file": ("big.txt", b"12345", "text/plain")})
    assert response.status_code == 413
    assert isolated_fastbox.list_uploads() == []
