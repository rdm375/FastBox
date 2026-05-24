from __future__ import annotations

import importlib
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


@pytest.fixture()
def isolated_fastbox(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Reload fastbox with filesystem constants redirected to a temp folder."""
    import fastbox

    module = importlib.reload(fastbox)
    monkeypatch.setattr(module, "BASE_DIR", tmp_path)
    monkeypatch.setattr(module, "STORAGE_DIR", tmp_path / "storage")
    monkeypatch.setattr(module, "UPLOADS_DIR", tmp_path / "storage" / "uploads")
    monkeypatch.setattr(module, "ATTACHMENTS_DIR", tmp_path / "storage" / "attachments")
    monkeypatch.setattr(module, "STATIC_DIR", tmp_path / "static")
    monkeypatch.setattr(module, "TEMPLATES_DIR", tmp_path / "templates")
    monkeypatch.setattr(module, "DATABASE_PATH", tmp_path / "fastbox.db")
    module.manager = module.ConnectionManager()
    return module


@pytest.fixture()
def client(isolated_fastbox):
    app = isolated_fastbox.create_app()
    return TestClient(app)
