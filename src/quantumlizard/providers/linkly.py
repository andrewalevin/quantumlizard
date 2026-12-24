
from __future__ import annotations

from pprint import pprint
from typing import Any

import requests
from redis import Redis

from .base import Provider
from .redis_store import RedisStore


class LinklyProvider(Provider):
    name = "linkly"

    def __init__(
        self,
        redis_client: Redis,
        api_key: str,
        workspace_id: str,
        api_url: str = "https://api.linklyhq.com/api/v1",
        redis_workspace_name: str = "quantumlizard",
        redis_encryption_key: str | None = None,
        redis_ttl: int | None = None
    ) -> None:
        self.redis_store = RedisStore(
            client=redis_client,
            workspace=redis_workspace_name,
            key_name=self.name,
            encryption_key=redis_encryption_key,
            ttl=redis_ttl
        )

        self.api_url = api_url.rstrip("/")
        self.api_key = api_key
        self.workspace_id = workspace_id

        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        }

    def create(self, url: str, ttl: int | None = None) -> dict[str, Any]:
        response = requests.post(
            f"{self.api_url}/link",
            headers=self.headers,
            json={"url": url, 'workspace_id': self.workspace_id},
            timeout=30,
        )

        if not response.ok:
            raise RuntimeError(
                f"Linkly API error ({response.status_code}): {response.text}"
            )

        data = response.json()

        short_url = data["full_url"]
        provider_id = str(data["id"])

        self.redis_store.save(
            short_url,
            {"provider_id": str(provider_id)},
            ttl=ttl,
        )

        return {
            "short_url": short_url,
            "provider_id": provider_id,
        }

    def update(self, short_url: str, url: str) -> dict[str, Any]:
        data = self.redis_store.get(short_url)

        if not data:
            raise KeyError(f"Short URL not found in Redis: {short_url}")

        provider_id = data.get("provider_id")

        if not provider_id:
            raise ValueError(f"Missing provider_id for {short_url}")

        response = requests.post(
            f"{self.api_url}/link",
            headers=self.headers,
            json={
                "id": int(provider_id),
                "url": url,
                "workspace_id": self.workspace_id,
            },
            timeout=30,
        )

        if not response.ok:
            raise RuntimeError(
                f"Linkly API error ({response.status_code}): {response.text}"
            )

        result = response.json()

        return {
            "short_url": result.get("full_url", short_url),
            "provider_id": str(result.get("id", provider_id)),
        }

    def supports_short_url(self, hostname: str) -> bool:
        return hostname.lower() in {
            "linkly.link",
            "www.linkly.link",
            "linkly.so",
            "www.linkly.so",
            "linklyhq.com",
            "www.linklyhq.com",
        }
