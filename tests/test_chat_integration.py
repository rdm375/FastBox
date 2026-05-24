from __future__ import annotations


def test_chat_page_shows_history(client, isolated_fastbox):
    isolated_fastbox.insert_chat_message(nickname="Ada", message="Persistent hello")
    response = client.get("/chat")
    assert response.status_code == 200
    assert "Global chat" in response.text
    assert "Persistent hello" in response.text
    assert "/ws/chat" in response.text


def test_websocket_connect_and_send_message(client, isolated_fastbox):
    with client.websocket_connect("/ws/chat") as ws:
        ws.send_json({"type": "message", "nickname": "Ada", "message": "Hello room"})
        data = ws.receive_json()
    assert data["nickname"] == "Ada"
    assert data["message"] == "Hello room"
    assert isolated_fastbox.list_chat_messages()[-1]["message"] == "Hello room"


def test_websocket_broadcast_to_two_clients(client):
    with client.websocket_connect("/ws/chat") as left:
        with client.websocket_connect("/ws/chat") as right:
            left.send_json({"type": "message", "nickname": "Left", "message": "Broadcast"})
            left_data = left.receive_json()
            right_data = right.receive_json()
    assert left_data["message"] == "Broadcast"
    assert right_data["message"] == "Broadcast"


def test_invalid_payload_handled_without_crash(client):
    with client.websocket_connect("/ws/chat") as ws:
        ws.send_text("not json")
        data = ws.receive_json()
        assert data["kind"] == "system"
        assert "Invalid message" in data["message"]
        ws.send_json({"type": "message", "nickname": "Ada", "message": "After invalid"})
        valid = ws.receive_json()
    assert valid["message"] == "After invalid"


def test_join_notification_is_persisted(client, isolated_fastbox):
    with client.websocket_connect("/ws/chat") as ws:
        ws.send_json({"type": "join", "nickname": "Ada"})
        data = ws.receive_json()
    assert data["kind"] == "system"
    assert "joined" in data["message"]
    assert isolated_fastbox.list_chat_messages()[-1]["kind"] == "system"


def test_unknown_chat_event_is_rejected(client):
    with client.websocket_connect("/ws/chat") as ws:
        ws.send_json({"type": "dance", "nickname": "Ada", "message": "Nope"})
        data = ws.receive_json()
    assert data["kind"] == "system"
    assert "Invalid message" in data["message"]
