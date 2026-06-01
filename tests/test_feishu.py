from __future__ import annotations

import hashlib
import json

from harper_loop.feishu import parse_text_message, verify_signature, verify_token


def test_verify_signature() -> None:
    body = b'{"hello":"world"}'
    timestamp = "1710000000"
    nonce = "abc"
    encrypt_key = "secret"
    signature = hashlib.sha256((timestamp + nonce + encrypt_key).encode("utf-8") + body).hexdigest()

    assert verify_signature(
        {
            "x-lark-request-timestamp": timestamp,
            "x-lark-request-nonce": nonce,
            "x-lark-signature": signature,
        },
        body,
        encrypt_key,
    )


def test_verify_token_from_header() -> None:
    assert verify_token({"header": {"token": "token-1"}}, "token-1")
    assert not verify_token({"header": {"token": "token-1"}}, "token-2")


def test_parse_text_message() -> None:
    payload = {
        "event": {
            "sender": {"sender_id": {"open_id": "ou_x"}},
            "message": {
                "message_id": "om_x",
                "chat_id": "oc_x",
                "message_type": "text",
                "content": json.dumps({"text": "hello"}),
            },
        }
    }

    event = parse_text_message(payload)

    assert event is not None
    assert event.message_id == "om_x"
    assert event.chat_id == "oc_x"
    assert event.sender_id == "ou_x"
    assert event.text == "hello"
