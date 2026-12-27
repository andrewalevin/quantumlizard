# Quantum Lizard

[![GitHub Tag](https://img.shields.io/github/v/tag/andrewalevin/quantumlizard?logo=github&logoColor=white)](https://github.com/andrewalevin/quantumlizard/tags)
[![PyPI Release](https://github.com/andrewalevin/quantumlizard/actions/workflows/release-pypi.yml/badge.svg)](https://github.com/andrewalevin/quantumlizard/actions/workflows/release-pypi.yml)
[![PyPI](https://img.shields.io/pypi/v/quantumlizard?logo=pypi&logoColor=white)](https://pypi.org/project/quantumlizard/)

https://github.com/andrewalevin/quantumlizard


Small Python package and CLI for creating short links and changing their
destinations through multiple providers.

## Install

```bash
python -m pip install quantumlizard
```

## CLI

Create a short link. Providers are tried in configured order; the first
successful provider wins:

```bash
quantumlizard https://example.com/long/path
```

Force a provider:

```bash
quantumlizard https://example.com --service skrat
```

List providers available in this installation:

```bash
quantumlizard services
```

Change the destination of a link previously created by this installation:

```bash
quantumlizard update https://skrat.im/abc123 https://example.org/new
```

The Skrat edit token is stored locally in
`~/.config/quantumlizard/links.json` (or `$XDG_CONFIG_HOME/quantumlizard/links.json`)
with owner-only permissions. Keep this file private: it contains credentials
that allow changing your links.

## Python API

```python
from quantumlizard import lizard_create_link, lizard_update_link, available_services

created = lizard_create_link("https://example.com")
print(created.short_url)

updated = lizard_update_link(
    "https://skrat.im/abc123",
    "https://example.org/new",
)
print(updated.short_url)

print(available_services())
```

To force a provider from Python:

```python
created = create_link("https://example.com", service="skrat")
```

`create_link` returns a `Link` object with `short_url`, `url`, `service`,
`provider_id`, and provider metadata. `update_link` uses the locally stored
edit token by default. It also accepts `edit_token=` explicitly.

## Development

```bash
python -m pip install -e ".[dev]"
pytest
```

Build and install locally:

```bash
bash scripts/build-install.sh
```

Publish to PyPI (configure credentials or a trusted publisher first):

```bash
bash scripts/publish-pypi.sh
```

## Providers

Providers are attempted in this order:

1. `skrat` — https://skrat.im/

New providers belong in `src/quantumlizard/providers/` and are registered
in `providers/registry.py`.










