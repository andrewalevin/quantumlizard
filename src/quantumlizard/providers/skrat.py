from __future__ import annotations

import json
from typing import Any

import requests
from redis import Redis

from .base import Provider
from .redis_store import RedisStore


class SkratProvider(Provider):
    name = "skrat"

    def __init__(
        self,
        redis_client: Redis,
        api_key: str | None = None,
        api_url: str = "https://skrat.im/api/v1/links",
        redis_workspace_name: str = "quantumlizard",
        redis_encryption_key: str | None = None,
        redis_ttl: int | None = None
    ) -> None:
        self.redis_store = RedisStore(
            client=redis_client,
            workspace=redis_workspace_name,
            key_name=self.name,
            encryption_key=redis_encryption_key,
            ttl=redis_ttl,
        )

        self.api_url = api_url.rstrip("/")
        self.headers = {"Content-Type": "application/json"}

        if api_key:
            self.headers["Authorization"] = f"Bearer {api_key}"


    def create(self, url: str, ttl: int | None = None) -> dict[str, Any]:
        print('TTL: ', ttl)

        response = requests.post(self.api_url, headers=self.headers, json={"url": url}, timeout=30)
        response.raise_for_status()

        data = response.json()
        short_url = data["short_url"]
        provider_id = data["id"]
        edit_token = data.get("edit_token")

        self.redis_store.save(
            short_url,
            {
                "provider_id": str(provider_id),
                "edit_token": edit_token,
            },
            ttl = ttl
        )

        return {"short_url": short_url, "provider_id": provider_id, "edit_token": edit_token}

    def update(self, short_url: str, url: str) -> dict[str, Any]:
        data = self.redis_store.get(short_url)
        edit_token = data.get("edit_token")

        if not edit_token:
            raise ValueError(f"No edit token found for {short_url}")

        response = requests.patch(
            f"{self.api_url}/{data['provider_id']}",
            headers={**self.headers, "X-Edit-Token": edit_token},
            json={"url": url},
            timeout=30,
        )
        response.raise_for_status()

        result = response.json()

        return {"short_url": result.get("short_url", short_url)}

    def supports_short_url(self, hostname: str) -> bool:
        return hostname.lower() in {"skrat.im", "www.skrat.im"}