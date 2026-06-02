from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class AgentInput:
    message_id: str
    chat_id: str
    sender_id: str
    text: str


@dataclass(frozen=True)
class AgentOutput:
    text: str


class Agent(Protocol):
    async def run(self, data: AgentInput) -> AgentOutput:
        """Return the bot reply for one inbound message."""


class EchoAgent:
    # Placeholder agent used until the production harness is wired in.
    async def run(self, data: AgentInput) -> AgentOutput:
        text = data.text.strip()
        if not text:
            return AgentOutput(text="我收到了你的消息。")
        return AgentOutput(text=f"收到：{text}")
