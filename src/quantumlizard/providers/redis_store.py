from __future__ import annotations

import base64
import hashlib
import hmac
import json
from typing import Any

from cryptography.fernet import Fernet
from redis import Redis


class RedisStore:
    def __init__(
        self,
        client: Redis,
        workspace: str,
        key_name: str,
        encryption_key: str | None = None,
        ttl: int | None = None,
    ) -> None:
        self.redis = client
        self.ttl = ttl

        self.hash_key = None
        self.fernet = None

        if encryption_key:
            self.hash_key = hashlib.sha256(encryption_key.encode()).digest()
            self.fernet = Fernet(base64.urlsafe_b64encode(self.hash_key))
            key_name = self._hash(key_name)

        self.key = f'{workspace}:{key_name}'

    def _hash(self, value: str) -> str:
        if self.hash_key is None:
            return value

        return hmac.new(
            self.hash_key,
            value.encode(),
            hashlib.sha256,
        ).hexdigest()

    def save(
        self,
        short_url: str,
        metadata: dict[str, Any],
        ttl: int | None = None,
    ) -> None:
        field = self._hash(short_url)
        data = json.dumps(metadata, ensure_ascii=False).encode()

        if self.fernet:
            data = self.fernet.encrypt(data)

        self.redis.hset(self.key, field, data)

        ttl = ttl or self.ttl
        if ttl:
            self.redis.hexpire(self.key, ttl, field)

    def get(self, short_url: str) -> dict[str, Any]:
        data = self.redis.hget(self.key, self._hash(short_url))

        if not data:
            raise ValueError(f"No metadata found for {short_url}")

        if self.fernet:
            data = self.fernet.decrypt(data)

        return json.loads(data)

    def delete(self, short_url: str) -> None:
        self.redis.hdel(self.key, self._hash(short_url))