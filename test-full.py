from __future__ import annotations

import os
from time import sleep

from dotenv import load_dotenv
from redis import Redis

from quantumlizard import QuantumLizard
from quantumlizard.providers.linkly import LinklyProvider
from quantumlizard.providers.skrat import SkratProvider

load_dotenv()


REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
QL_REDIS_ENCRYPTION_KEY = os.getenv("QL_REDIS_ENCRYPTION_KEY")

QL_LINKLY_API_KEY = os.getenv("QL_LINKLY_API_KEY")
QL_LINKLY_WORKSPACE_ID = os.getenv("QL_LINKLY_WORKSPACE_ID")



redis_client = Redis.from_url(REDIS_URL, decode_responses=True)

lizard = QuantumLizard(
    providers=(
        SkratProvider(
            redis_client=redis_client,
            redis_ttl=None,
            redis_encryption_key=QL_REDIS_ENCRYPTION_KEY,
        ),
        LinklyProvider(
            redis_client=redis_client,
            redis_ttl=None,
            redis_encryption_key=QL_REDIS_ENCRYPTION_KEY,
            api_key=str(QL_LINKLY_API_KEY),
            workspace_id=str(QL_LINKLY_WORKSPACE_ID)
        )
    )
)


def main() -> None:
    print("Available services:")
    print(lizard.available_services())

    destination_url = "https://github.com/krakjoe/apcu"
    #destination_url = "https://github.com/krakjoe"

    print("\nCreating link...")

    short_url = lizard.create_link(destination_url, service="linkly", ttl=30)
    #short_url = lizard.create_link(destination_url, service="skrat", ttl=30)
    print(f"Short URL: {short_url}")
    print('sleep ... ')
    sleep(5)

    updated_destination_url = "https://flightradar24.com/"

    print("\nUpdating link...")
    updated_url = lizard.update_link(
        short_url,
        updated_destination_url,
    )
    print(f"Updated URL: {updated_url}")


if __name__ == "__main__":
    main()
