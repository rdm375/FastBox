from __future__ import annotations

import os
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest
import requests


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def wait_for_app(base_url: str, timeout: float = 10.0) -> None:
    deadline = time.time() + timeout
    last_error: Exception | None = None
    while time.time() < deadline:
        try:
            response = requests.get(f"{base_url}/health", timeout=0.5)
            if response.status_code == 200:
                return
        except Exception as exc:  # pragma: no cover - diagnostics only
            last_error = exc
        time.sleep(0.2)
    raise AssertionError(f"FastBox did not start: {last_error}")


def make_runtime_copy(tmp_path: Path) -> Path:
    source = Path(__file__).resolve().parents[1]
    runtime = tmp_path / "fastbox_runtime"
    ignore = shutil.ignore_patterns(".pytest_cache", "__pycache__", "*.pyc", "fastbox.db", "storage")
    shutil.copytree(source, runtime, ignore=ignore)
    return runtime


def test_app_launches_and_homepage_renders(tmp_path: Path):
    runtime = make_runtime_copy(tmp_path)
    port = free_port()
    env = os.environ.copy()
    env["PYTHONUNBUFFERED"] = "1"
    process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "fastbox:app", "--host", "127.0.0.1", "--port", str(port)],
        cwd=runtime,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    try:
        base_url = f"http://127.0.0.1:{port}"
        wait_for_app(base_url)
        response = requests.get(base_url, timeout=2)
        assert response.status_code == 200
        assert "FastBox" in response.text
        assert "Upload a file" in response.text
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()


def test_e2e_upload_download_and_list(tmp_path: Path):
    runtime = make_runtime_copy(tmp_path)
    port = free_port()
    process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "fastbox:app", "--host", "127.0.0.1", "--port", str(port)],
        cwd=runtime,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    try:
        base_url = f"http://127.0.0.1:{port}"
        wait_for_app(base_url)
        upload_response = requests.post(
            f"{base_url}/upload",
            files={"file": ("browser-ish.txt", b"from e2e", "text/plain")},
            allow_redirects=False,
            timeout=3,
        )
        assert upload_response.status_code == 200
        assert upload_response.json()["original_filename"] == "browser-ish.txt"

        files_page = requests.get(f"{base_url}/files", timeout=3)
        assert "browser-ish.txt" in files_page.text
        assert "from e2e" not in files_page.text

        import re

        match = re.search(r'/download/([0-9a-f-]{36})', files_page.text)
        assert match is not None
        download = requests.get(f"{base_url}/download/{match.group(1)}", timeout=3)
        assert download.status_code == 200
        assert download.content == b"from e2e"
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()


@pytest.mark.browser
def test_browser_upload_download_file_picker_and_drag_drop(tmp_path: Path):
    pytest.importorskip("playwright.sync_api")
    from playwright.sync_api import Error, sync_playwright

    runtime = make_runtime_copy(tmp_path)
    port = free_port()
    process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "fastbox:app", "--host", "127.0.0.1", "--port", str(port)],
        cwd=runtime,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    try:
        base_url = f"http://127.0.0.1:{port}"
        wait_for_app(base_url)
        drag_file = tmp_path / "dragdrop.txt"
        drag_file.write_text("drag and drop", encoding="utf-8")
        upload_file = tmp_path / "browser.txt"
        upload_file.write_text("browser upload", encoding="utf-8")

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch()
                page = browser.new_page()
                page.goto(base_url)
                with page.expect_file_chooser() as chooser_info:
                    page.dblclick("#dropzone")
                chooser_info.value.set_files(str(upload_file))
                page.wait_for_function("document.body.innerText.includes(\"browser.txt\")")
                assert page.url == base_url + "/"
                assert "browser.txt" in page.text_content("body")

                page.goto(base_url)
                # Build the drag/drop payload inside the browser. Playwright's
                # Python dispatch_event helper does not reliably serialize file
                # buffers into DataTransfer.files across browser versions, which
                # can make this test skip even when real drag/drop works.
                page.evaluate(
                    """
                    ({ selector, filename, mimeType, text }) => {
                        const target = document.querySelector(selector);
                        const dataTransfer = new DataTransfer();
                        dataTransfer.items.add(new File([text], filename, { type: mimeType }));

                        for (const eventName of ['dragenter', 'dragover', 'drop']) {
                            const event = new DragEvent(eventName, {
                                bubbles: true,
                                cancelable: true,
                                dataTransfer,
                            });
                            target.dispatchEvent(event);
                        }
                    }
                    """,
                    {
                        "selector": "#dropzone",
                        "filename": "dragdrop.txt",
                        "mimeType": "text/plain",
                        "text": drag_file.read_text(encoding="utf-8"),
                    },
                )
                page.wait_for_function("document.body.innerText.includes(\"dragdrop.txt\")")
                assert page.url == base_url + "/"
                assert "dragdrop.txt" in page.text_content("body")

                with page.expect_download() as download_info:
                    page.click("a[href^='/download/']")
                downloaded = download_info.value
                assert downloaded.suggested_filename in {"browser.txt", "dragdrop.txt"}
                browser.close()
        except Error as exc:
            pytest.skip(f"Playwright browser is not installed or not usable: {exc}")
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()


def test_e2e_board_create_reply_refresh_and_markdown(client):
    created = client.post("/thread", data={"title": "E2E Thread", "nickname": "Tester", "body": "Hello **Phase 3**"}, follow_redirects=False)
    assert created.status_code == 303
    location = created.headers["location"]
    thread_id = location.rsplit("/", 1)[-1]
    replied = client.post("/reply", data={"thread_id": thread_id, "nickname": "ReplyBot", "body": "Refresh *works*"}, follow_redirects=False)
    assert replied.status_code == 303
    page = client.get(location)
    refreshed = client.get(location)
    assert "E2E Thread" in refreshed.text
    assert "<strong>Phase 3</strong>" in page.text
    assert "<em>works</em>" in refreshed.text


def test_e2e_board_attachment_upload_flow(client):
    from io import BytesIO
    created = client.post(
        "/thread",
        data={"title": "Attachment E2E", "nickname": "Tester", "body": "Image attached"},
        files={"attachment": ("retro.gif", BytesIO(b"GIF89a"), "image/gif")},
        follow_redirects=False,
    )
    assert created.status_code == 303
    page = client.get(created.headers["location"])
    assert "retro.gif" in page.text
    assert "Image attached" in page.text


def test_e2e_media_upload_preview_pdf_and_filter(client):
    image = client.post("/upload", files={"file": ("preview.png", b"png bytes", "image/png")}, follow_redirects=False)
    pdf = client.post("/upload", files={"file": ("manual.pdf", b"%PDF-1.4\n", "application/pdf")}, follow_redirects=False)
    assert image.status_code == 200
    assert pdf.status_code == 200

    media_page = client.get("/files?view=gallery")
    assert "preview.png" in media_page.text
    assert "manual.pdf" in media_page.text
    assert "<img" in media_page.text
    assert "<iframe" in media_page.text

    image_filter = client.get("/files?view=gallery&type=image")
    assert "preview.png" in image_filter.text
    assert "manual.pdf" not in image_filter.text

    pdf_filter = client.get("/files?view=gallery&type=pdf")
    assert "manual.pdf" in pdf_filter.text
    assert "preview.png" not in pdf_filter.text


def test_e2e_media_video_playback_markup(client):
    response = client.post("/upload", files={"file": ("movie.webm", b"webm bytes", "video/webm")}, follow_redirects=False)
    assert response.status_code == 200
    media_page = client.get("/files?view=gallery&type=video")
    assert "movie.webm" in media_page.text
    assert "<video" in media_page.text
    assert "controls" in media_page.text
