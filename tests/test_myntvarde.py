from datetime import date
from unittest.mock import patch

import pytest
import myntvikt
from berakningslogik import berakna_myntvarde


@pytest.mark.parametrize('valor', ['daler', 'riksdaler'])
def test_basvikt(valor):
    assert getattr(myntvikt, valor) == pytest.approx(24.83)


@pytest.mark.parametrize('valor, andel', [('mark', 4), ('skilling', 48), ('penning', 768)])
def test_silvervikt_per_valor(valor, andel):
    assert getattr(myntvikt, valor) == pytest.approx(24.83 / andel, abs=0.000500001)


@patch('berakningslogik.cached_silver_price', return_value=10.0)
def test_total_silvervikt(mock_pris):
    resultat = berakna_myntvarde('Mark', 1790, 6.2084, antal=3)
    assert resultat['total_vikt'] == pytest.approx(18.625)


@patch('berakningslogik.cached_silver_price', return_value=10.0)
def test_delsummor_och_slutpris(mock_pris):
    resultat = berakna_myntvarde('Daler', 1790, 24.83, antal=2)
    assert resultat['metallvarde'] == pytest.approx(496.60)
    assert resultat['alderspaslag'] == (date.today().year - 1790) * 10
    assert resultat['totalt_varde'] == pytest.approx(
        resultat['metallvarde'] + resultat['alderspaslag']
    )


def test_berakning_anvander_cache(monkeypatch):
    import cache

    monkeypatch.setattr(cache, '_cache', {'silver_price': None, 'price_fetched_at': 0})
    with patch('cache.get_silver_price_per_gram', return_value=10.0) as hamta:
        for _ in range(2):
            resultat = berakna_myntvarde('Daler', 1790, 24.83)
            assert resultat['silverpris_sek_per_gram'] == 10.0
        hamta.assert_called_once()
