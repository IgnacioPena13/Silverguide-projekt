"""Tester för berakningslogik.py.

Silverpriset mockas så testerna blir snabba och förutsägbara.
"""

from unittest.mock import patch

import pytest

from berakningslogik import *


# ---------------------------------------------------------------------------
# validera_valor (importerad via "from validering import *")
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("indata", ["Daler", "daler", "DALER", "  daler  ", "DaLER"])
def test_validera_valor_normaliserar_till_gemener(indata):
    assert validera_valor(indata) == "daler"


def test_validera_valor_med_svenska_tecken():
    assert validera_valor("Öre") == "öre"
    assert validera_valor("ÖRTUG") == "örtug"


@pytest.mark.parametrize("indata", ["krona", "", None, "euro"])
def test_validera_valor_ogiltig(indata):
    with pytest.raises(ValueError):
        validera_valor(indata)


# ---------------------------------------------------------------------------
# validera_artal
# ---------------------------------------------------------------------------

def test_validera_artal_giltigt_heltal():
    assert validera_artal(1654) == 1654
    assert validera_artal("1654") == 1654


@pytest.mark.parametrize("indata", [MINSTA_ARTAL, STORSTA_ARTAL])
def test_validera_artal_gransvarden_ok(indata):
    assert validera_artal(indata) == indata


@pytest.mark.parametrize("indata", [MINSTA_ARTAL - 1, STORSTA_ARTAL + 1])
def test_validera_artal_utanfor_intervall(indata):
    with pytest.raises(ValueError):
        validera_artal(indata)


@pytest.mark.parametrize("indata", ["abc", None, "", "1654.5"])
def test_validera_artal_ogiltig(indata):
    with pytest.raises(ValueError):
        validera_artal(indata)


# ---------------------------------------------------------------------------
# berakna_myntvarde
# ---------------------------------------------------------------------------

@pytest.fixture
def fast_kurs():
    """Ersätter nätanropet med ett fast pris på 10 kr/g."""
    with patch("berakningslogik.get_silver_price_per_gram", return_value=10.0):
        yield 10.0


def test_berakna_myntvarde_retur_har_forvantade_nycklar(fast_kurs):
    res = berakna_myntvarde("Daler", 1654, 2.0, antal=1)
    assert set(res) == {
        "valor",
        "artal",
        "antal",
        "vikt",
        "penning",
        "silverpris_sek_per_gram",
        "totalt_varde",
    }


def test_berakna_myntvarde_penning_utan_alderspaverkan():
    with patch("berakningslogik.get_silver_price_per_gram", return_value=10.0):
        res = berakna_myntvarde("Penning", STANDARD_BAS_AR, 1.0, antal=1)
    assert res["totalt_varde"] == pytest.approx(10.0)
    assert res["valor"] == "Penning"
    assert res["artal"] == STANDARD_BAS_AR
    assert res["vikt"] == 1.0
    assert res["penning"] == 1
    assert res["antal"] == 1


def test_berakna_myntvarde_daler_med_antal(fast_kurs):
    antal = 5
    res = berakna_myntvarde("Daler", 1654, 2.0, antal=antal)
    forvantat = (
        fast_kurs              # kurs
        * 768                  # penning per daler
        * antal
        * 2.0                  # vikt
        + (STANDARD_BAS_AR - 1654) * 10
    )
    assert res["totalt_varde"] == pytest.approx(forvantat)
    assert res["penning"] == 768
    assert res["antal"] == antal


def test_berakna_myntvarde_antal_som_strang(fast_kurs):
    """Formulär skickar alltid strängar, t.ex. "3"."""
    res = berakna_myntvarde("Penning", STANDARD_BAS_AR, 1.0, antal="3")
    assert res["antal"] == 3
    assert res["totalt_varde"] == pytest.approx(30.0)


def test_berakna_myntvarde_default_antal_ar_ett(fast_kurs):
    # Anropas utan antal → default 1
    res = berakna_myntvarde("Penning", STANDARD_BAS_AR, 1.0)
    assert res["antal"] == 1


def test_berakna_myntvarde_valor_normaliseras(fast_kurs):
    res = berakna_myntvarde("DALER", 1654, 2.0, antal=1)
    assert res["valor"] == "Daler"


def test_berakna_myntvarde_ogiltig_valor(fast_kurs):
    with pytest.raises(ValueError):
        berakna_myntvarde("krona", 1654, 2.0, antal=1)


def test_berakna_myntvarde_ogiltigt_artal(fast_kurs):
    with pytest.raises(ValueError):
        berakna_myntvarde("Daler", 999, 2.0, antal=1)


def test_berakna_myntvarde_ogiltig_vikt(fast_kurs):
    with pytest.raises(ValueError):
        berakna_myntvarde("Daler", 1654, -1.0, antal=1)


def test_berakna_myntvarde_negativt_antal(fast_kurs):
    with pytest.raises(ValueError):
        berakna_myntvarde("Daler", 1654, 2.0, antal=-1)


def test_berakna_myntvarde_ogiltigt_antal(fast_kurs):
    with pytest.raises(ValueError):
        berakna_myntvarde("Daler", 1654, 2.0, antal="abc")


def test_berakna_myntvarde_saknar_silverpris():
    with patch("berakningslogik.get_silver_price_per_gram", return_value=None):
        with pytest.raises(ValueError, match="silverpriset"):
            berakna_myntvarde("Daler", 1654, 2.0, antal=1)