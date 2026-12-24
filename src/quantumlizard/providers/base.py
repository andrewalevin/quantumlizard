
from __future__ import annotations

from abc import ABC, abstractmethod
from redis import Redis


class Provider(ABC):
    name: str = ""

    def configure_redis(
        self,
        redis_client: Redis,
        redis_ttl: int | None = None,
        redis_encryption_key: str | None = None,
    ) -> None:
        raise NotImplementedError(
            f"{self.name} does not support Redis configuration"
        )

    @abstractmethod
    def create(self, url: str, ttl: int | None = None) -> dict:
        raise NotImplementedError

    @abstractmethod
    def update(self, short_url: str, url: str) -> dict:
        raise NotImplementedError

    @abstractmethod
    def supports_short_url(self, hostname: str) -> bool:
        raise NotImplementedError
