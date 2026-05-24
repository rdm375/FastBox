from __future__ import annotations


def upload(client, name: str, body: bytes, content_type: str):
    return client.post("/upload", files={"file": (name, body, content_type)}, follow_redirects=False)


def test_media_route_lists_image_preview(client):
    response = upload(client, "pixel.png", b"not really png", "image/png")
    assert response.status_code == 200
    page = client.get("/media")
    assert page.status_code == 200
    assert "Media browser" in page.text
    assert "pixel.png" in page.text
    assert "<img" in page.text


def test_media_filtering(client):
    upload(client, "pixel.png", b"image", "image/png")
    upload(client, "notes.txt", b"hello", "text/plain")
    images = client.get("/media?type=image")
    assert images.status_code == 200
    assert "pixel.png" in images.text
    assert "notes.txt" not in images.text
    other = client.get("/media?type=other")
    assert other.status_code == 200
    assert "notes.txt" in other.text


def test_media_detail_pdf_embed(client):
    upload(client, "guide.pdf", b"%PDF-1.4\n%fake", "application/pdf")
    listing = client.get("/media?type=pdf")
    assert "guide.pdf" in listing.text
    assert "<iframe" in listing.text
    import re
    match = re.search(r'href="(/media/[^"]+)"', listing.text)
    assert match
    detail = client.get(match.group(1))
    assert detail.status_code == 200
    assert "height=\"620\"" in detail.text
    assert "application/pdf" in detail.text


def test_media_video_and_audio_rendering(client):
    upload(client, "clip.mp4", b"video bytes", "video/mp4")
    upload(client, "sound.mp3", b"audio bytes", "audio/mpeg")
    videos = client.get("/media?type=video")
    audio = client.get("/media?type=audio")
    assert "<video" in videos.text
    assert "clip.mp4" in videos.text
    assert "<audio" in audio.text
    assert "sound.mp3" in audio.text


def test_invalid_media_handling(client):
    assert client.get("/media?type=bogus").status_code == 400
    assert client.get("/media/does-not-exist").status_code == 404


def test_media_file_serving_uses_download_endpoint(client):
    upload(client, "photo.webp", b"webp", "image/webp")
    listing = client.get("/media?type=image")
    import re
    match = re.search(r'src="/download/([^"]+)"', listing.text)
    assert match
    served = client.get(f"/download/{match.group(1)}")
    assert served.status_code == 200
    assert served.content == b"webp"
