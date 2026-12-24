from urllib.parse import urlparse


def validate_url(url: str) -> str:
    from urllib.parse import urlparse

    value = url.strip()
    if not value:
        raise ValueError("URL must not be empty.")
    if not value.startswith(("http://", "https://")):
        value = f"https://{value}"
    parsed = urlparse(value)
    if not parsed.scheme or not parsed.netloc:
        raise ValueError(f"Invalid URL: {url!r}")
    return value


def get_hostname(url: str) -> str:
    return (urlparse(url).hostname or "").lower()