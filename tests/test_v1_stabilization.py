import pytest
from pathlib import Path


def test_v1_config_stats_and_pages(client, isolated_fastbox, tmp_path):
    assert isolated_fastbox.app_config()["version"] == "1.0.0"
    work = tmp_path / "sizes"
    assert isolated_fastbox.directory_size(work / "missing") == 0
    work.mkdir()
    (work / "a.txt").write_text("abc")
    assert isolated_fastbox.directory_size(work) == 3
    assert "Configuration" in isolated_fastbox.config_page_html()
    assert "Storage statistics" in isolated_fastbox.stats_page_html()
    assert "Admin tools" in isolated_fastbox.admin_page_html("Done")
    assert "Recent item IDs" in isolated_fastbox.admin_page_html("Done")
    assert "Return home" in isolated_fastbox.error_page_html(404, "Missing")
    assert client.get("/config").status_code == 200
    assert client.get("/stats").status_code == 200
    assert client.get("/admin").status_code == 200
    assert client.get("/favicon.ico").status_code == 200


def test_v1_admin_password_and_delete_upload(client, isolated_fastbox):
    response = client.post("/upload", files={"file": ("admin.txt", b"delete me", "text/plain")})
    assert response.status_code == 200
    upload = isolated_fastbox.list_uploads()[0]
    admin_html = isolated_fastbox.admin_page_html()
    assert upload["id"] in admin_html
    assert "Delete item" in admin_html
    assert "Admin password for delete buttons" in admin_html
    assert isolated_fastbox.admin_password_valid("fastbox")
    with pytest.raises(isolated_fastbox.HTTPException):
        isolated_fastbox.require_admin("wrong")
    bad = client.post("/admin/delete", data={"password": "wrong", "item_id": upload["id"]})
    assert bad.status_code == 403
    missing = client.post("/admin/delete", data={"password": "fastbox", "item_id": "missing"})
    assert missing.status_code == 404
    ok = client.post("/admin/delete", data={"password": "fastbox", "item_id": upload["id"]})
    assert ok.status_code == 200
    assert isolated_fastbox.get_upload(upload["id"]) is None
    assert not isolated_fastbox.delete_upload("missing")


def test_v1_admin_delete_thread(client, isolated_fastbox):
    thread = isolated_fastbox.create_thread(title="Admin thread", nickname="Ada", body="hello")
    isolated_fastbox.create_reply(thread_id=thread["id"], nickname="Bob", body="reply")
    assert not isolated_fastbox.delete_thread("missing")
    ok = client.post("/admin/delete", data={"password": "fastbox", "item_id": thread["id"]})
    assert ok.status_code == 200
    assert isolated_fastbox.get_thread(thread["id"]) is None


def test_v1_more_branches(isolated_fastbox, client):
    with pytest.raises(ValueError):
        isolated_fastbox.validate_nickname(None)
    with pytest.raises(ValueError):
        isolated_fastbox.sanitize_chat_message(None)
    assert isolated_fastbox.highlight_text("plain", "") == "plain"
    assert isolated_fastbox.search_content("", "all") == []
    reply = isolated_fastbox.create_thread(title="Reply target", nickname="A", body="Body")
    r = isolated_fastbox.create_reply(thread_id=reply["id"], nickname="B", body="needle")
    assert isolated_fastbox.search_result_url({"source_type": "reply", "source_id": r["id"]}).startswith("/thread/")
    assert isolated_fastbox.search_result_url({"source_type": "unknown", "source_id": "x"}) == "/"
    assert isolated_fastbox.search_content("needle", "replies")
    assert isolated_fastbox.detect_mime_type("unknown", content_type="text/custom") == "text/custom"
    assert isolated_fastbox.detect_mime_type("unknown", stored_path=Path("picture.png")) == "image/png"
    assert isolated_fastbox.detect_mime_type("unknown") == "application/octet-stream"
    assert "message system" in isolated_fastbox.chat_history_html([{"kind":"system","created_at":"now","message":"hi"}])
    assert "No threads" in isolated_fastbox.board_list_html([])
    assert "post" in isolated_fastbox.thread_page_html(reply, [])
    assert client.get("/thread/missing").status_code == 404
    assert client.get("/attachment/missing.png").status_code == 404

import asyncio
from starlette.requests import Request


def test_v1_rendering_and_missing_media_branches(client, isolated_fastbox):
    assert "No media files" in isolated_fastbox.media_grid_html([])
    thread = isolated_fastbox.create_thread(title="Listed", nickname="Ada", body="Body")
    rows = isolated_fastbox.list_threads()
    assert "Listed" in isolated_fastbox.board_list_html(rows)
    # Missing media file branch.
    client.post("/upload", files={"file": ("preview.png", b"fake", "image/png")})
    upload = isolated_fastbox.list_uploads()[0]
    (isolated_fastbox.UPLOADS_DIR / upload["stored_filename"]).unlink()
    assert client.get(f"/media/{upload['id']}").status_code == 404


def test_v1_attachment_success_and_reply_error(client, isolated_fastbox):
    attachment_name = "sample.png"
    (isolated_fastbox.ATTACHMENTS_DIR / attachment_name).write_bytes(b"png")
    assert client.get(f"/attachment/{attachment_name}").status_code == 200
    response = client.post("/reply", data={"thread_id": "missing", "nickname": "A", "body": "B"})
    assert response.status_code == 400


def test_v1_websocket_rate_limit_branch(client, isolated_fastbox, monkeypatch):
    monkeypatch.setattr(isolated_fastbox, "rate_limit_allows_message", lambda nickname: False)
    with client.websocket_connect("/ws/chat") as websocket:
        websocket.send_json({"type": "message", "nickname": "Slow", "message": "nope"})
        payload = websocket.receive_json()
        assert payload["message"] == "Rate limit exceeded."


def test_v1_unhandled_exception_handler(isolated_fastbox):
    handler = isolated_fastbox.app.exception_handlers[Exception]
    scope = {"type": "http", "method": "GET", "path": "/boom", "headers": []}
    request = Request(scope)
    response = asyncio.run(handler(request, RuntimeError("boom")))
    assert response.status_code == 500
    assert b"Unexpected server error" in response.body
