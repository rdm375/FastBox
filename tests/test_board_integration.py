from __future__ import annotations

from io import BytesIO


def test_board_listing(client):
    response = client.get("/board")
    assert response.status_code == 200
    assert "Message board" in response.text
    assert "Create thread" in response.text
    assert "attachment-zone" in response.text
    assert "drop-input attachment-input" in response.text


def test_thread_creation_endpoint(client):
    response = client.post("/thread", data={"title": "Launch", "nickname": "Ada", "body": "Hello **board**"}, follow_redirects=False)
    assert response.status_code == 303
    thread_page = client.get(response.headers["location"])
    assert thread_page.status_code == 200
    assert "Launch" in thread_page.text
    assert "<strong>board</strong>" in thread_page.text


def test_reply_endpoint(client):
    response = client.post("/thread", data={"title": "Replies", "nickname": "Ada", "body": "Start"}, follow_redirects=False)
    location = response.headers["location"]
    thread_id = location.rsplit("/", 1)[-1]
    reply = client.post("/reply", data={"thread_id": thread_id, "nickname": "Grace", "body": "A reply"}, follow_redirects=False)
    assert reply.status_code == 303
    page = client.get(location)
    assert "A reply" in page.text
    assert "Grace" in page.text


def test_invalid_post_handling(client):
    response = client.post("/thread", data={"title": "", "nickname": "Ada", "body": ""})
    assert response.status_code == 400


def test_xss_prevention(client):
    response = client.post("/thread", data={"title": "XSS", "nickname": "<b>Ada</b>", "body": "<script>alert(1)</script><img src=x onerror=alert(1)>"}, follow_redirects=False)
    page = client.get(response.headers["location"])
    assert "alert(1)" not in page.text
    assert "onerror" not in page.text
    assert "&lt;img" in page.text
    assert "&lt;b&gt;Ada&lt;/b&gt;" in page.text


def test_attachment_upload_flow(client):
    response = client.post(
        "/thread",
        data={"title": "Image", "nickname": "Anon", "body": "Attached"},
        files={"attachment": ("pixel.png", BytesIO(b"fakepng"), "image/png")},
        follow_redirects=False,
    )
    assert response.status_code == 303
    page = client.get(response.headers["location"])
    assert "pixel.png" in page.text
    assert "/attachment/" in page.text
