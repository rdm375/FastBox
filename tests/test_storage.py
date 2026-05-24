from __future__ import annotations

import re

import pytest
from fastapi import HTTPException
from starlette.datastructures import UploadFile


def test_sanitize_filename_blocks_path_traversal(isolated_fastbox):
    assert isolated_fastbox.sanitize_filename("../../secret.txt") == "secret.txt"
    assert isolated_fastbox.sanitize_filename("folder\\evil.txt") == "folderevil.txt"


@pytest.mark.parametrize("bad_name", ["", None, "..", "   .   "])
def test_sanitize_filename_rejects_invalid_names(isolated_fastbox, bad_name):
    with pytest.raises(ValueError):
        isolated_fastbox.sanitize_filename(bad_name)


def test_sanitize_filename_replaces_unsafe_characters(isolated_fastbox):
    assert isolated_fastbox.sanitize_filename("my<script>.txt") == "my_script_.txt"


def test_generate_upload_id_returns_uuid(isolated_fastbox):
    upload_id = isolated_fastbox.generate_upload_id()
    assert re.fullmatch(r"[0-9a-f-]{36}", upload_id)


def test_validate_upload_raises_http_error_for_missing_name(isolated_fastbox):
    upload = UploadFile(filename="", file=None)
    with pytest.raises(HTTPException) as exc:
        isolated_fastbox.validate_upload(upload)
    assert exc.value.status_code == 400


def test_format_file_size(isolated_fastbox):
    assert isolated_fastbox.format_file_size(512) == "512 B"
    assert isolated_fastbox.format_file_size(1536) == "1.5 KB"
