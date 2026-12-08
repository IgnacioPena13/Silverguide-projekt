import time

import requests

TROY_OUNCE_I_GRAM = 31.1034768
SILVER_API_URL = "https://api.gold-api.com/price/XAG"
VALUTA_API_URL = "https://api.frankfurter.app/latest?from=USD&to=SEK"
STANDARD_TIMEOUT_SEK = 5
STANDARD_CACHE_TTL_SEK = 3600


class SilverprisFel(RuntimeError):
    """Kastas när silverpriset inte kan hämtas och ingen cache finns."""


_cache = {
    "pris_per_gram": None,
    "uppdaterad": None,
    "hamtad_vid": 0.0,
}


def rensa_cache():
    """Nollställer den cachade silverpriset (användbart i tester)."""
    _cache["pris_per_gram"] = None
    _cache["uppdaterad"] = None
    _cache["hamtad_vid"] = 0.0


def _hamta_json(url, timeout):
    svar = requests.get(url, timeout=timeout)
    svar.raise_for_status()
    return svar.json()


def hamta_silverpris_sek_per_gram(
    timeout=STANDARD_TIMEOUT_SEK,
    cache_ttl=STANDARD_CACHE_TTL_SEK,
    tvinga_uppdatering=False,
):
    """Hämtar aktuellt silverpris i SEK per gram med cache och felhantering.

    Använder gold-api.com (XAG i USD/troy oz) och Frankfurter (USD -> SEK).
    Returnerar en dict med 'pris_per_gram', 'uppdaterad' och 'fran_cache'.
    """
    nu = time.monotonic()
    har_cache = _cache["pris_per_gram"] is not None
    if not tvinga_uppdatering and har_cache and (nu - _cache["hamtad_vid"]) < cache_ttl:
        return {
            "pris_per_gram": _cache["pris_per_gram"],
            "uppdaterad": _cache["uppdaterad"],
            "fran_cache": True,
        }

    try:
        silver_data = _hamta_json(SILVER_API_URL, timeout)
        valuta_data = _hamta_json(VALUTA_API_URL, timeout)

        pris_usd_oz = float(silver_data["price"])
        usd_till_sek = float(valuta_data["rates"]["SEK"])
        if pris_usd_oz <= 0 or usd_till_sek <= 0:
            raise ValueError("Ogiltigt pris eller växelkurs från API.")

        pris_sek_gram = (pris_usd_oz / TROY_OUNCE_I_GRAM) * usd_till_sek
        uppdaterad = silver_data.get("updatedAt") or valuta_data.get("date")
    except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
        if har_cache:
            return {
                "pris_per_gram": _cache["pris_per_gram"],
                "uppdaterad": _cache["uppdaterad"],
                "fran_cache": True,
            }
        raise SilverprisFel(
            "Kunde inte hämta aktuellt silverpris just nu. Försök igen senare."
        ) from exc

    _cache["pris_per_gram"] = pris_sek_gram
    _cache["uppdaterad"] = uppdaterad
    _cache["hamtad_vid"] = nu

    return {
        "pris_per_gram": pris_sek_gram,
        "uppdaterad": uppdaterad,
        "fran_cache": False,
    }
