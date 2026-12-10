import pytest
import requests

import webscraping

#--------Låtsas-HTML (samma struktur som libertysilver.se)--------

FORSTASIDA = """
<html><body>
<table>
  <tr><th>Ädelmetall</th><th>Spotpris</th><th></th><th>+/- %</th><th></th></tr>
  <tr><td><a href="/diagram/?xau=1">Guld</a></td><td>38&nbsp;830,83 kr</td><td></td><td>-1.39%</td><td></td></tr>
  <tr><td><a href="/diagram/?xau=1">Guld</a></td><td>1&nbsp;248,44 kr</td><td></td><td>-1.39%</td><td></td></tr>
  <tr><td><a href="/diagram/?xag=1">Silver</a></td><td>464,72 kr</td><td></td><td>-3.40%</td><td></td></tr>
  <tr><td><a href="/diagram/?xag=1">Silver</a></td><td>14,94 kr</td><td></td><td>-3.40%</td><td></td></tr>
</table>
</body></html>
"""

SILVERMYNT = """
<html><body>
<div class="produkt">
  <div>
    <h2><a href="/kopa/produkt/silverbuffalo">Silver Buffalo - 1 oz</a></h2>
    <p>Finvikt: 1 troy oz (31,1 gram)</p>
    <p><a href="/salja/">Sälja till Liberty Silver: 438 kr styck</a></p>
  </div>
  <div><p>Pris/gram: 20,35 kr</p></div>
  <table>
    <tr><th>Antal</th><th>Pris/styck</th></tr>
    <tr><td>Oavsett antal</td><td>633 kr</td></tr>
  </table>
</div>
<div class="produkt">
  <div>
    <h2><a href="/kopa/produkt/silverkoala1kg">Silver Koala - 1 kg</a></h2>
    <p>Finvikt: 1 kg (32,151 troy oz)</p>
    <p><a href="/salja/">Sälja till Liberty Silver: 13&nbsp;783 kr styck</a></p>
  </div>
  <div><p>Pris/gram: 24,14 kr</p></div>
</div>
<h2>Annan rubrik utan produktlänk</h2>
</body></html>
"""


class FalsktSvar:
    
    def __init__(self, text):
        self.text = text


@pytest.fixture
def falsk_sajt(monkeypatch):
    """ Ersätter requests.get och sparra vilka adresser som anropades."""
    anropande = []

    def falskt_get(url, *args, **kwargs):
        anropande.append(url)
        if "/kopa/" in url:
            return FalsktSvar(SILVERMYNT)
        return FalsktSvar(FORSTASIDA)

    monkeypatch.setattr(requests, "get", falskt_get)
    return anropande

#----------parse_sek--------

@pytest.mark.parametrize(
    ("text", "forvantat"),
    [
        ("38 854,84 kr", 38854.84),
        ("16,75kr", 16.75),
        ("13\xa0804 kr", 13804.0), # hårt mellannslag, som sidan 
        ("531 kr", 531.0),
    ],
    )

def test_parse_sek_tolkar_svenska_priser(text, forvantat):
    assert webscraping.parse_sek(text) == forvantat 

def test_parse_sek_utan_siffror_ger_none():
    assert webscraping.parse_sek("kr") is None


#-------- parse_weight_grams --------

def test_vikt_i_gram_inom_parentes():
    assert webscraping.parse_weight_grams("Finvikt: 1 troy oz (31,1 gram)") == 31.1

def test_vikt_i_kilo_raknas_om_till_gram():
    assert webscraping.parse_weight_grams("Finvikt: 1kg (32,151 troy oz)") == 1000.0

def test_vikt_saknas_ger_none():
    assert webscraping.parse_weight_grams("Diameter: 38.6 mm") is None

# ---------get spot_prices--------

def test_spotpriser_laser_fran_tabellen(falsk_sajt):
    priser = webscraping.get_spot_prices()
    assert len(priser) == 4
    assert priser[3] == {"metal": "Silver", "price_sek": 14.94, "change": "-3.40%"}

def test_spotpriser_hamtas_fran_forstasidan(falsk_sajt):
    webscraping.get_spot_prices()
    assert falsk_sajt == ["https://www.libertysilver.se/"]

def test_spotpriser_utan_tabell_ger_tom_lista(monkeypatch):
    monkeypatch.setattr(
        webscraping.requests, "get", lambda url, **kwargs: FalsktSvar("<html></html>")
        )
    
    assert webscraping.get_spot_prices() == []


#------- get_silver_price_per_gram --------


def test_silverpris_per_gram_valjer_gramraden(falsk_sajt):
    # Två silverrader finns (troy oz och gram) - gram är lägre
    assert webscraping.get_silver_price_per_gram() == 14.94


def test_silverpris_saknas_ger_none(monkeypatch):
    monkeypatch.setattr(
        webscraping.requests, "get", lambda url, **kwargs: FalsktSvar("<html></html>")
        )
    
    assert webscraping.get_silver_price_per_gram() is None


def test_natverksfel_skickas_vidare(monkeypatch):
    def trasig(url, **kwargs):
        raise requests.ConnectionError("Nätverksfel")
    
    
    monkeypatch.setattr(webscraping.requests, "get", trasig)
    
    with pytest.raises(requests.ConnectionError):
        webscraping.get_silver_price_per_gram()


#------- get_coins-------

def test_mynt_hittades_och_rubriker_utan_lank_hoppas_over(falsk_sajt):
    mynt = webscraping.get_coins()
    assert [m["name"] for m in mynt] == ["Silver Buffalo - 1 oz", "Silver Koala - 1 kg"]


def test_mynt_far_alla_falt(falsk_sajt):
    buffalo = webscraping.get_coins()[0] # namn på falskt mynt
    assert buffalo == {
        "name": "Silver Buffalo - 1 oz",
        "url": "https://www.libertysilver.se/kopa/produkt/silverbuffalo",
        "weight_g": 31.1,
        "price_per_gram": 20.35,
        "price_each": 633.0,
        "buyback": 438.0,
    }



def test__utan_pristabell_far_price_each_none(falsk_sajt):
    koala = webscraping.get_coins()[1] # namn på falskt mynt
    assert koala["price_each"] is None
    assert koala["weight_g"] == 1000.0
    assert koala["buyback"] == 13783.0


def test_kategori_anvands_i_adressen(falsk_sajt):
    webscraping.get_coins("guldmynt")
    assert falsk_sajt == ["https://www.libertysilver.se/kopa/guldmynt"]

