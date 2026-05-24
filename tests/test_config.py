from __future__ import annotations


def login_to_portal(client):
    return client.post("/portal/login", data={"password": "fastbox"}, follow_redirects=False)


def test_configuration_constants_exist(isolated_fastbox):
    assert isolated_fastbox.APP_NAME == "FastBox"
    assert isolated_fastbox.APP_VERSION == "1.0.0"
    assert isolated_fastbox.HOST == "0.0.0.0"
    assert isolated_fastbox.PORT == 8000
    assert isolated_fastbox.MAX_UPLOAD_BYTES > 0
    assert isolated_fastbox.DEFAULT_ACCENT_COLOR.startswith("#")


def test_accent_color_settings(client, isolated_fastbox):
    assert isolated_fastbox.validate_accent_color("#ABC123") == "#abc123"
    assert isolated_fastbox.accent_soft_rgba("#0000ff") == "rgba(0, 0, 255, 0.18)"
    isolated_fastbox.set_accent_color("#ff7850")
    assert isolated_fastbox.get_accent_color() == "#ff7850"
    assert isolated_fastbox.get_setting("missing", "fallback") == "fallback"
    themed_html = isolated_fastbox.render_page("Theme", "<p><a href='/'>ok</a></p>").body.decode()
    assert "#ff7850" in themed_html
    assert "--accent-strong:#ff7850" in themed_html
    assert "a{color:var(--accent)}" in themed_html
    assert "#7cff7c" not in themed_html

    unauthenticated = client.get("/config", follow_redirects=False)
    assert unauthenticated.status_code == 303
    assert unauthenticated.headers["location"] == "/portal"

    login_to_portal(client)
    page = client.get("/config")
    assert page.status_code == 200
    assert b"Save configuration" in page.content
    assert b"Admin password" not in page.content
    assert b"max_upload" in page.content
    assert b"max_attachment" in page.content

    ok = client.post("/config/accent", data={"accent_color": "#b388ff"})
    assert ok.status_code == 200
    assert b"Accent color updated" in ok.content
    assert isolated_fastbox.get_accent_color() == "#b388ff"
    bad = client.post("/config/accent", data={"accent_color": "red"})
    assert bad.status_code == 400
    client.cookies.clear()
    denied = client.post("/config/accent", data={"accent_color": "#32cd32"})
    assert denied.status_code == 403


def test_editable_runtime_configuration(client, isolated_fastbox):
    assert isolated_fastbox.validate_megabytes("25", label="Max upload") == 25
    assert isolated_fastbox.bytes_to_megabytes(2 * 1024 * 1024) == 2
    assert isolated_fastbox.megabytes_to_bytes(3) == 3 * 1024 * 1024

    login_to_portal(client)
    page = client.get("/config")
    assert page.status_code == 200
    assert b"max_upload" in page.content
    assert b"max_attachment" in page.content
    assert b"Save configuration" in page.content
    assert b"Authenticated through the admin portal" in page.content

    ok = client.post("/config/settings", data={"max_upload_mb": "64", "max_attachment_mb": "12", "accent_color": "#50dcff"})
    assert ok.status_code == 200
    assert b"Configuration updated" in ok.content
    assert isolated_fastbox.get_max_upload_bytes() == 64 * 1024 * 1024
    assert isolated_fastbox.get_max_attachment_bytes() == 12 * 1024 * 1024
    assert isolated_fastbox.get_accent_color() == "#50dcff"

    bad_size = client.post("/config/settings", data={"max_upload_mb": "0", "max_attachment_mb": "12", "accent_color": "#50dcff"})
    assert bad_size.status_code == 400
    client.cookies.clear()
    denied = client.post("/config/settings", data={"max_upload_mb": "64", "max_attachment_mb": "12", "accent_color": "#50dcff"})
    assert denied.status_code == 403


def test_ensure_directories_creates_uploads_directory(isolated_fastbox):
    isolated_fastbox.ensure_directories()
    assert isolated_fastbox.STORAGE_DIR.is_dir()
    assert isolated_fastbox.UPLOADS_DIR.is_dir()
    assert isolated_fastbox.STATIC_DIR.is_dir()
    assert isolated_fastbox.TEMPLATES_DIR.is_dir()
