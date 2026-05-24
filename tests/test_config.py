from __future__ import annotations


def test_configuration_constants_exist(isolated_fastbox):
    assert isolated_fastbox.APP_NAME == "FastBox"
    assert isolated_fastbox.APP_VERSION == "1.0.0"
    assert isolated_fastbox.HOST == "0.0.0.0"
    assert isolated_fastbox.PORT == 8000
    assert isolated_fastbox.MAX_UPLOAD_BYTES > 0


def test_ensure_directories_creates_uploads_directory(isolated_fastbox):
    isolated_fastbox.ensure_directories()
    assert isolated_fastbox.STORAGE_DIR.is_dir()
    assert isolated_fastbox.UPLOADS_DIR.is_dir()
    assert isolated_fastbox.STATIC_DIR.is_dir()
    assert isolated_fastbox.TEMPLATES_DIR.is_dir()
