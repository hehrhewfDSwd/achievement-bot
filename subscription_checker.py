# -*- coding: utf-8 -*-
import os

import aiohttp

CHECKER_URL = os.environ.get("CHECKER_URL", "").rstrip("/")
CHECKER_API_KEY = os.environ.get("CHECKER_API_KEY")
BOT_NAME = os.environ.get("BOT_NAME", "UnknownBot")


async def is_subscribed(user_id: int, channel: str, username: str | None = None) -> bool:
    """Проверка подписки на один канал."""
    async with aiohttp.ClientSession() as session:
        async with session.get(
            f"{CHECKER_URL}/check",
            params={
                "user_id": user_id,
                "channel": channel,
                "bot_name": BOT_NAME,
                "username": username or "",
            },
            headers={"X-API-Key": CHECKER_API_KEY},
            timeout=aiohttp.ClientTimeout(total=10),
        ) as resp:
            data = await resp.json()
            return data.get("subscribed", False)


async def is_subscribed_to_all(user_id: int, channels: list[str], username: str | None = None) -> bool:
    """Проверка подписки сразу на несколько каналов одним запросом."""
    async with aiohttp.ClientSession() as session:
        async with session.get(
            f"{CHECKER_URL}/check_many",
            params={
                "user_id": user_id,
                "channels": ",".join(channels),
                "bot_name": BOT_NAME,
                "username": username or "",
            },
            headers={"X-API-Key": CHECKER_API_KEY},
            timeout=aiohttp.ClientTimeout(total=10),
        ) as resp:
            data = await resp.json()
            return data.get("all_subscribed", False)
