import pytest
import requests

import cache


@pytest.fixture(autouse=True)
def tom_cache():
    """Töm cachen före varje test så att testerna inte påverkar varandra."""
    cache._cache.update(
        {
            "silver_price": None,
            "price_fetched_at": 0,
            "coins": None,
            "coins_fetched_at": 0,
        }
    )


@pytest.fixture
def klocka(monkeypatch):
    """En låtsasklocka som vi kan spola fram i stället för att vänta en timme."""
    tid = {"nu": 1_000_000.0}
    monkeypatch.setattr(cache.time, "time", lambda: tid["nu"])
    return tid


@pytest.fixture
def falsk_hamtning(monkeypatch):
    """Ersätter webbskrapningen och räknar hur många gånger den anropas."""
    anrop = {"antal": 0}

    def hamta():
        anrop["antal"] += 1
        return 15.0

    monkeypatch.setattr(cache, "get_silver_price_per_gram", hamta)
    return anrop


def test_forsta_anropet_hamtar_pris(klocka, falsk_hamtning):
    assert cache.cached_silver_price() == 15.0
    assert falsk_hamtning["antal"] == 1


def test_andra_anropet_inom_en_timme_anvander_cache(klocka, falsk_hamtning):
    cache.cached_silver_price()
    klocka["nu"] += 30 * 60  # 30 minuter senare
    cache.cached_silver_price()
    assert falsk_hamtning["antal"] == 1  # ingen ny hämtning


def test_efter_en_timme_hamtas_nytt_pris(klocka, falsk_hamtning):
    cache.cached_silver_price()
    klocka["nu"] += 60 * 60 + 1  # drygt en timme senare
    cache.cached_silver_price()
    assert falsk_hamtning["antal"] == 2


def test_gammalt_pris_behalls_om_sidan_ar_nere(klocka, monkeypatch):
    monkeypatch.setattr(cache, "get_silver_price_per_gram", lambda: 15.0)
    cache.cached_silver_price()

    def trasig():
        raise requests.ConnectionError("libertysilver.se svarar inte")

    monkeypatch.setattr(cache, "get_silver_price_per_gram", trasig)
    klocka["nu"] += 60 * 60 + 1
    assert cache.cached_silver_price() == 15.0


def test_inget_pris_om_forsta_hamtningen_misslyckas(klocka, monkeypatch):
    def trasig():
        raise requests.ConnectionError("nere")

    monkeypatch.setattr(cache, "get_silver_price_per_gram", trasig)
    assert cache.cached_silver_price() is None


def test_mynt_cachas(klocka, monkeypatch):
    anrop = {"antal": 0}

    def hamta(kategori):
        anrop["antal"] += 1
        return [{"name": "Silver Buffalo"}]

    monkeypatch.setattr(cache, "get_coins", hamta)
    cache.cached_coins()
    cache.cached_coins()
    assert anrop["antal"] == 1


def test_mynt_ger_tom_lista_om_sidan_ar_nere(klocka, monkeypatch):
    def trasig(kategori):
        raise requests.ConnectionError("nere")

    monkeypatch.setattr(cache, "get_coins", trasig)
    assert cache.cached_coins() == []
