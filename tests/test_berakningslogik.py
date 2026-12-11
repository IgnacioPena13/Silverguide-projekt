"""Tester för berakningslogik.py.

Silverpriset, penningvärdet och myntvikterna byts ut mot fasta värden,
så att testerna inte hämtar något från internet och inte påverkas när
de riktiga vikterna läggs in.

Kör med:  python -m pytest -v
"""

import pytest

import berakningslogik
from berakningslogik import (
    STANDARD_BAS_AR,
    berakna_myntgrupper,
    berakna_myntvarde,
    hamta_vikt,
)

KURS = 10.0  # kr per gram
TESTVIKTER = {
    "daler": 20.0,
    "mark": 5.0,
    "ferding": 2.0,
    "öre": 1.0,
    "örtug": 0.5,
    "fyrk": 0.25,
    "penning": 0.1,
}


@pytest.fixture(autouse=True)
def fasta_varden(monkeypatch):
    """Körs före varje test: fast silverpris, penningvärde 1 och testvikter."""
    monkeypatch.setattr(berakningslogik, "cached_silver_price", lambda: KURS)
    monkeypatch.setattr(berakningslogik, "till_penningar", lambda **kw: 1)
    monkeypatch.setattr(berakningslogik, "MYNTVIKTER", TESTVIKTER)


def forvantat_varde(antal, vikt, artal):
    """Samma formel som berakning.py, med penningvärde 1."""
    return KURS * antal * vikt + (STANDARD_BAS_AR - artal) * 10


# ---------- hamta_vikt ----------


def test_hamta_vikt_ger_vikt_for_valoren():
    assert hamta_vikt("daler") == 20.0


def test_hamta_vikt_bryr_sig_inte_om_stora_bokstaver():
    assert hamta_vikt("Daler") == 20.0


def test_hamta_vikt_saknad_valor_ger_valueerror(monkeypatch):
    monkeypatch.setattr(berakningslogik, "MYNTVIKTER", {})
    with pytest.raises(ValueError):
        hamta_vikt("daler")


# ---------- berakna_myntvarde (en myntgrupp) ----------


def test_en_myntgrupp_ger_ratt_totalvarde():
    resultat = berakna_myntvarde(valor="Daler", artal=1654, antal=2)
    assert resultat["totalt_varde"] == pytest.approx(forvantat_varde(2, 20.0, 1654))


def test_vikten_hamtas_fran_tabellen():
    resultat = berakna_myntvarde(valor="Mark", artal=1700, antal=1)
    assert resultat["vikt"] == 5.0


def test_metallvarde_plus_alderspaslag_blir_totalvarde():
    resultat = berakna_myntvarde(valor="Daler", artal=1654, antal=3)
    assert resultat["metallvarde"] + resultat["alderspaslag"] == pytest.approx(
        resultat["totalt_varde"]
    )


def test_alderspaslag_raknas_fran_basaret():
    resultat = berakna_myntvarde(valor="Öre", artal=1900, antal=1)
    assert resultat["alderspaslag"] == (STANDARD_BAS_AR - 1900) * 10


def test_antal_none_raknas_som_ett_mynt():
    resultat = berakna_myntvarde(valor="Daler", artal=1654, antal=None)
    assert resultat["antal"] == 1


def test_inget_silverpris_ger_valueerror(monkeypatch):
    monkeypatch.setattr(berakningslogik, "cached_silver_price", lambda: None)
    with pytest.raises(ValueError):
        berakna_myntvarde(valor="Daler", artal=1654, antal=1)


def test_okand_valor_ger_valueerror():
    with pytest.raises(ValueError):
        berakna_myntvarde(valor="Dukat", artal=1654, antal=1)


# ---------- berakna_myntgrupper (flera grupper + totalsumma) ----------


def test_flera_myntgrupper_summeras_till_total():
    grupper = [
        {"valor": "Daler", "artal": 1654, "antal": 2},
        {"valor": "Örtug", "artal": 1450, "antal": 5},
    ]
    resultat = berakna_myntgrupper(grupper)

    forvantat = forvantat_varde(2, 20.0, 1654) + forvantat_varde(5, 0.5, 1450)
    assert resultat["total"] == pytest.approx(forvantat)
    assert len(resultat["grupper"]) == 2


def test_total_ar_summan_av_gruppernas_varden():
    grupper = [
        {"valor": "Mark", "artal": 1600, "antal": 1},
        {"valor": "Fyrk", "artal": 1500, "antal": 10},
        {"valor": "Penning", "artal": 1300, "antal": 4},
    ]
    resultat = berakna_myntgrupper(grupper)
    summa = sum(g["totalt_varde"] for g in resultat["grupper"])
    assert resultat["total"] == pytest.approx(summa)


def test_silverpriset_skickas_med_i_resultatet():
    resultat = berakna_myntgrupper([{"valor": "Daler", "artal": 1654, "antal": 1}])
    assert resultat["silverpris"] == KURS


def test_tom_lista_ger_valueerror():
    with pytest.raises(ValueError):
        berakna_myntgrupper([])


def test_penningvarde_paverkar_inte_priset(monkeypatch):
    monkeypatch.setattr(berakningslogik, "till_penningar", lambda **kw: 768)
    resultat = berakna_myntvarde(valor="Daler", artal=1654, antal=2)
    assert resultat["totalt_varde"] == pytest.approx(forvantat_varde(2, 20.0, 1654))
