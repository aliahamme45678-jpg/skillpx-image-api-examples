"""List public SkillPX image models and quote a resolution without an API key."""

import argparse
from decimal import Decimal
import sys

import requests


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("size", nargs="?", default="2048x1152", help="Width x height or tier.")
    args = parser.parse_args()

    response = requests.get(
        "https://api.skillpx.com/api/v1/developer/models",
        params={"size": args.size},
        timeout=(10, 30),
    )
    response.raise_for_status()

    print(f"{'Model ID':<25} {'Status':<12} {'Supported tiers':<16} Size quote")
    for model in response.json()["data"]["models"]:
        quote = model["size_quote"]
        summary = f"{quote['size']} {quote['status']}"
        if quote["status"] == "available" and quote.get("price_credits") is not None:
            credits = Decimal(str(quote["price_credits"]))
            summary = (
                f"{quote['size']} / {quote['billing_tier']} / "
                f"CNY {credits / 10:.2f} ({credits} credits)"
            )
        print(
            f"{model['id']:<25} {model['status']:<12} "
            f"{', '.join(model['resolutions']):<16} {summary}"
        )


if __name__ == "__main__":
    try:
        main()
    except (requests.RequestException, KeyError, ValueError) as error:
        sys.exit(f"Model lookup failed: {error}")
