from __future__ import annotations

import hashlib
import hmac
import json
from dataclasses import dataclass
from typing import Any, Dict, Optional

import httpx

from harper_loop.config import Settings


@dataclass(frozen=True)
class FeishuMessageEvent:
    message_id: str
    chat_id: str
    sender_id: str
    text: str


def verify_signature(headers: Dict[str, str], body: bytes, encrypt_key: str) -> bool:
    if not encrypt_key:
        return True

    timestamp = headers.get("x-lark-request-timestamp", "")
    nonce = headers.get("x-lark-request-nonce", "")
    signature = headers.get("x-lark-signature", "")
    if not timestamp or not nonce or not signature:
        return False

    raw = (timestamp + nonce + encrypt_key).encode("utf-8") + body
    expected = hashlib.sha256(raw).hexdigest()
    return hmac.compare_digest(expected, signature)


def verify_token(payload: Dict[str, Any], verification_token: str) -> bool:
    if not verification_token:
        return True

    token = payload.get("token") or (payload.get("header") or {}).get("token")
    return hmac.compare_digest(str(token or ""), verification_token)


def parse_text_message(payload: Dict[str, Any]) -> Optional[FeishuMessageEvent]:
    event = payload.get("event") or {}
    message = event.get("message") or {}
    if message.get("message_type") != "text":
        return None

    content = message.get("content") or "{}"
    try:
        content_data = json.loads(content)
    except json.JSONDecodeError:
        content_data = {}

    sender = event.get("sender") or {}
    sender_id = sender.get("sender_id") or {}
    return FeishuMessageEvent(
        message_id=str(message.get("message_id") or ""),
        chat_id=str(message.get("chat_id") or ""),
        sender_id=str(sender_id.get("open_id") or sender_id.get("user_id") or ""),
        text=str(content_data.get("text") or ""),
    )


class FeishuClient:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._tenant_access_token: Optional[str] = None

    async def _get_tenant_access_token(self) -> str:
        if self._tenant_access_token:
            return self._tenant_access_token

        if not self._settings.feishu_app_id or not self._settings.feishu_app_secret:
            raise RuntimeError("FEISHU_APP_ID and FEISHU_APP_SECRET are required to send replies")

        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(
                f"{self._settings.feishu_api_base}/auth/v3/tenant_access_token/internal",
                json={
                    "app_id": self._settings.feishu_app_id,
                    "app_secret": self._settings.feishu_app_secret,
                },
            )
            response.raise_for_status()
            data = response.json()

        token = data.get("tenant_access_token")
        if not token:
            raise RuntimeError(f"Feishu token response did not include tenant_access_token: {data}")

        self._tenant_access_token = str(token)
        return self._tenant_access_token

    async def reply_text(self, message_id: str, text: str) -> None:
        token = await self._get_tenant_access_token()
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(
                f"{self._settings.feishu_api_base}/im/v1/messages/{message_id}/reply",
                headers={"Authorization": f"Bearer {token}"},
                json={
                    "msg_type": "text",
                    "content": json.dumps({"text": text}, ensure_ascii=False),
                },
            )
            response.raise_for_status()
