"""Cache för data från libertysilver.se – sparar resultatet i 1 timme."""

import time

import requests

from webscraping import get_coins, get_silver_price_per_gram

CACHE_SECONDS = 60 * 60  # 1 timme
_cache = {
    "silver_price": None,
    "price_fetched_at": 0,
    "coins": None,
    "coins_fetched_at": 0,
}


def cached_silver_price():
    if (
        _cache["silver_price"] is None
        or time.time() - _cache["price_fetched_at"] > CACHE_SECONDS
    ):
        try:
            _cache["silver_price"] = get_silver_price_per_gram()
            _cache["price_fetched_at"] = time.time()
        except (requests.RequestException, ValueError) as e:
            print("Kunde inte hämta silverpris:", e)
    return _cache["silver_price"]


def cached_coins():
    if (
        _cache["coins"] is None
        or time.time() - _cache["coins_fetched_at"] > CACHE_SECONDS
    ):
        try:
            _cache["coins"] = get_coins("silvermynt")
            _cache["coins_fetched_at"] = time.time()
        except (requests.RequestException, ValueError) as e:
            print("Kunde inte hämta mynt:", e)
            return []
    return _cache["coins"]
