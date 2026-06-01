from __future__ import annotations

from fastapi import FastAPI, HTTPException, Request

from harper_loop.agent import AgentInput, EchoAgent
from harper_loop.config import settings
from harper_loop.feishu import FeishuClient, parse_text_message, verify_signature, verify_token

app = FastAPI(title="HarperLoopProject")
agent = EchoAgent()
feishu_client = FeishuClient(settings)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/feishu/events")
async def feishu_events(request: Request) -> dict[str, object]:
    body = await request.body()
    payload = await request.json()

    if not verify_token(payload, settings.feishu_verification_token):
        raise HTTPException(status_code=401, detail="Invalid Feishu verification token")

    if payload.get("type") == "url_verification":
        return {"challenge": payload.get("challenge", "")}

    headers = {key.lower(): value for key, value in request.headers.items()}
    if not verify_signature(headers, body, settings.feishu_encrypt_key):
        raise HTTPException(status_code=401, detail="Invalid Feishu signature")

    event_type = (payload.get("header") or {}).get("event_type")
    if event_type != "im.message.receive_v1":
        return {"code": 0, "msg": "ignored"}

    event = parse_text_message(payload)
    if event is None:
        return {"code": 0, "msg": "non-text ignored"}

    reply = await agent.run(
        AgentInput(
            message_id=event.message_id,
            chat_id=event.chat_id,
            sender_id=event.sender_id,
            text=event.text,
        )
    )

    await feishu_client.reply_text(event.message_id, reply.text)
    return {"code": 0, "msg": "ok"}
