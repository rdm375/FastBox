from __future__ import annotations

import pytest


class FakeWebSocket:
    def __init__(self, fail: bool = False):
        self.accepted = False
        self.sent = []
        self.fail = fail

    async def accept(self):
        self.accepted = True

    async def send_json(self, payload):
        if self.fail:
            raise RuntimeError("closed")
        self.sent.append(payload)


@pytest.mark.asyncio
async def test_connection_manager_connect_broadcast_disconnect(isolated_fastbox):
    manager = isolated_fastbox.ConnectionManager()
    ws = FakeWebSocket()
    await manager.connect(ws)
    assert ws.accepted is True
    assert manager.active_connections == [ws]

    await manager.broadcast({"message": "hello"})
    assert ws.sent == [{"message": "hello"}]

    manager.disconnect(ws)
    assert manager.active_connections == []


@pytest.mark.asyncio
async def test_broadcast_removes_stale_connections(isolated_fastbox):
    manager = isolated_fastbox.ConnectionManager()
    stale = FakeWebSocket(fail=True)
    await manager.connect(stale)
    await manager.broadcast({"message": "hello"})
    assert manager.active_connections == []


def test_message_persistence(isolated_fastbox):
    isolated_fastbox.init_db()
    item = isolated_fastbox.insert_chat_message(nickname="Ada", message="Hello")
    messages = isolated_fastbox.list_chat_messages()
    assert messages == [item]
    assert messages[0]["nickname"] == "Ada"
    assert messages[0]["message"] == "Hello"


def test_nickname_validation(isolated_fastbox):
    assert isolated_fastbox.validate_nickname("  Ada  ") == "Ada"
    assert len(isolated_fastbox.validate_nickname("x" * 100)) == isolated_fastbox.MAX_NICKNAME_CHARS
    with pytest.raises(ValueError):
        isolated_fastbox.validate_nickname("   ")


def test_message_sanitization(isolated_fastbox):
    assert isolated_fastbox.sanitize_chat_message("<b>hello</b>") == "&lt;b&gt;hello&lt;/b&gt;"
    with pytest.raises(ValueError):
        isolated_fastbox.sanitize_chat_message("")


def test_invalid_message_kind_rejected(isolated_fastbox):
    isolated_fastbox.init_db()
    with pytest.raises(ValueError):
        isolated_fastbox.insert_chat_message(nickname="Ada", message="Hello", kind="bad")


def test_rate_limit_hook_defaults_to_allow(isolated_fastbox):
    assert isolated_fastbox.rate_limit_allows_message("Ada") is True
