# HarperLoopProject

Feishu bot automation reply service with a small agent harness.

## What is included

- FastAPI callback server for Feishu/Lark event subscriptions
- URL verification challenge handling
- Optional callback signature verification with `FEISHU_ENCRYPT_KEY`
- Verification token check with `FEISHU_VERIFICATION_TOKEN`
- A replaceable agent harness for reply generation
- Feishu text reply client scaffold

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
uvicorn harper_loop.main:app --reload --port 8000
```

Health check:

```bash
curl http://127.0.0.1:8000/health
```

Feishu callback URL:

```text
https://<your-public-domain>/feishu/events
```

For local development, expose port `8000` with a tunnel such as ngrok or cloudflared, then configure the public URL in Feishu Developer Console.

## Environment

| Variable | Required | Description |
| --- | --- | --- |
| `FEISHU_APP_ID` | yes for replies | Feishu app id |
| `FEISHU_APP_SECRET` | yes for replies | Feishu app secret |
| `FEISHU_VERIFICATION_TOKEN` | recommended | Feishu event verification token |
| `FEISHU_ENCRYPT_KEY` | optional | Used to verify callback signatures |
| `FEISHU_API_BASE` | optional | Defaults to China Feishu OpenAPI |
| `BOT_REPLY_MODE` | optional | `echo` by default |

## Next steps

1. Create a Feishu custom app and enable bot capability.
2. Subscribe to `im.message.receive_v1`.
3. Add permissions for receiving and sending messages.
4. Configure the callback URL `/feishu/events`.
5. Replace `EchoAgent` with your real Harness agent implementation.
