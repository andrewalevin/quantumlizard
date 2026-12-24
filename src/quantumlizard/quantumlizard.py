from __future__ import annotations

from quantumlizard.providers.base import Provider
from .utils import get_hostname, validate_url


class QuantumLizard:
    def __init__(self, providers: tuple[Provider, ...]) -> None:
        self.providers = providers

    def available_services(self) -> list[dict[str, str]]:
        return [{"name": p.name} for p in self.providers]

    def get_provider(self, name: str) -> Provider:
        for provider in self.providers:
            if provider.name == name:
                return provider

        raise ValueError(f"Unknown provider: {name}")

    def get_provider_by_url(self, short_url: str) -> Provider:
        hostname = get_hostname(short_url)

        for provider in self.providers:
            if provider.supports_short_url(hostname):
                return provider

        raise ValueError(f"Unsupported short URL: {short_url}")

    def create_link(self, destination_url: str, service: str | None = None, ttl: int | None = None) -> str:
        destination_url = validate_url(destination_url)
        selected = (self.get_provider(service),) if service else self.providers
        errors = []

        for provider in selected:
            try:
                return provider.create(destination_url, ttl)["short_url"]
            except Exception as exc:
                errors.append(f"{provider.name}: {exc}")

        raise RuntimeError("Link creation failed: " + "; ".join(errors)) from None

    def update_link(self, short_url: str, destination_url: str) -> str:
        short_url, destination_url = validate_url(short_url), validate_url(destination_url)
        provider = self.get_provider_by_url(short_url)
        return provider.update(short_url, destination_url).get("short_url", short_url)