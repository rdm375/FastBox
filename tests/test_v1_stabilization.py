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
    assert "Moderation tools" in isolated_fastbox.moderation_page_html("Done")
    assert "Recent item IDs" in isolated_fastbox.moderation_page_html("Done")
    assert "Return home" in isolated_fastbox.error_page_html(404, "Missing")
    assert client.get("/config", follow_redirects=False).status_code == 303
    client.post("/admin/login", data={"password": "fastbox"}, follow_redirects=False)
    assert client.get("/config").status_code == 200
    assert client.get("/stats").status_code == 200
    assert client.get("/moderation").status_code == 200
    assert client.get("/favicon.ico").status_code == 200


def test_v1_moderation_password_and_delete_upload(client, isolated_fastbox):
    response = client.post("/upload", files={"file": ("moderation.txt", b"delete me", "text/plain")})
    assert response.status_code == 200
    upload = isolated_fastbox.list_uploads()[0]
    moderation_html = isolated_fastbox.moderation_page_html()
    assert upload["id"] in moderation_html
    assert "Delete selected items" in moderation_html
    assert "Moderation password" in moderation_html
    assert "name='item_ids'" in moderation_html
    assert isolated_fastbox.moderation_password_valid("fastbox")
    with pytest.raises(isolated_fastbox.HTTPException):
        isolated_fastbox.require_moderation("wrong")
    bad = client.post("/moderation/delete", data={"password": "wrong", "item_ids": upload["id"]})
    assert bad.status_code == 403
    empty = client.post("/moderation/delete", data={"password": "fastbox"})
    assert empty.status_code == 400
    missing = client.post("/moderation/delete", data={"password": "fastbox", "item_ids": "missing"})
    assert missing.status_code == 404
    ok = client.post("/moderation/delete", data={"password": "fastbox", "item_ids": upload["id"]})
    assert ok.status_code == 200
    assert isolated_fastbox.get_upload(upload["id"]) is None
    assert not isolated_fastbox.delete_upload("missing")


def test_v1_moderation_delete_thread(client, isolated_fastbox):
    thread = isolated_fastbox.create_thread(title="Moderation thread", nickname="Ada", body="hello")
    isolated_fastbox.create_reply(thread_id=thread["id"], nickname="Bob", body="reply")
    assert not isolated_fastbox.delete_thread("missing")
    ok = client.post("/moderation/delete", data={"password": "fastbox", "item_ids": thread["id"]})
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
    assert client.get(f"/files/{upload['id']}").status_code == 404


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


def test_v1_moderation_delete_chat_message(client, isolated_fastbox):
    message = isolated_fastbox.insert_chat_message(nickname="Ada", message="delete this chat")
    moderation_html = isolated_fastbox.moderation_page_html()
    assert message["id"] in moderation_html
    assert "Chat messages" in moderation_html
    assert isolated_fastbox.get_chat_message(message["id"])["message"] == "delete this chat"
    ok = client.post("/moderation/delete", data={"password": "fastbox", "item_ids": message["id"]})
    assert ok.status_code == 200
    assert "Deleted 1 item(s): chat message" in ok.text
    assert isolated_fastbox.get_chat_message(message["id"]) is None
    assert not isolated_fastbox.delete_chat_message("missing")


def test_v1_moderation_delete_board_attachment(client, isolated_fastbox):
    attachment = {
        "stored_filename": "attached.png",
        "original_filename": "attached.png",
        "content_type": "image/png",
    }
    (isolated_fastbox.ATTACHMENTS_DIR / attachment["stored_filename"]).write_bytes(b"png")
    thread = isolated_fastbox.create_thread(title="With attachment", nickname="Ada", body="hello", attachment=attachment)

    moderation_html = isolated_fastbox.moderation_page_html()
    assert "Board attachments" in moderation_html
    assert attachment["stored_filename"] in moderation_html
    assert isolated_fastbox.get_board_attachment(attachment["stored_filename"])["parent_id"] == thread["id"]

    response = client.post("/moderation/delete", data={"password": "fastbox", "item_ids": attachment["stored_filename"]})
    assert response.status_code == 200
    assert "Deleted 1 item(s): board attachment" in response.text
    assert isolated_fastbox.get_board_attachment(attachment["stored_filename"]) is None
    assert not (isolated_fastbox.ATTACHMENTS_DIR / attachment["stored_filename"]).exists()
    assert isolated_fastbox.get_thread(thread["id"])["attachment_filename"] is None
    assert not isolated_fastbox.delete_board_attachment("missing.png")


def test_v1_delete_thread_removes_board_attachment_file(isolated_fastbox):
    attachment = {
        "stored_filename": "thread-delete.png",
        "original_filename": "thread-delete.png",
        "content_type": "image/png",
    }
    isolated_fastbox.ensure_directories()
    isolated_fastbox.init_db()
    path = isolated_fastbox.ATTACHMENTS_DIR / attachment["stored_filename"]
    path.write_bytes(b"png")
    thread = isolated_fastbox.create_thread(title="Delete attached", nickname="Ada", body="hello", attachment=attachment)
    assert path.exists()
    assert isolated_fastbox.delete_thread(thread["id"])
    assert not path.exists()


def test_v1_moderation_batch_delete_multiple_items(client, isolated_fastbox):
    response = client.post("/upload", files={"file": ("batch.txt", b"delete me", "text/plain")})
    assert response.status_code == 200
    upload = isolated_fastbox.list_uploads()[0]
    message = isolated_fastbox.insert_chat_message(nickname="Ada", message="batch delete chat")

    ok = client.post("/moderation/delete", data={"password": "fastbox", "item_ids": [upload["id"], message["id"]]})
    assert ok.status_code == 200
    assert "Deleted 2 item(s)" in ok.text
    assert isolated_fastbox.get_upload(upload["id"]) is None
    assert isolated_fastbox.get_chat_message(message["id"]) is None


def test_admin_link_is_not_advertised_in_public_navigation(client):
    page = client.get('/')
    assert page.status_code == 200
    assert b'href="/admin"' not in page.content

    direct = client.get('/admin')
    assert direct.status_code == 200
    assert b'Admin password' in direct.content
