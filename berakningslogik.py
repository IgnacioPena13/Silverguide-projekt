"""Orkestrerar beräkningen av ett mynts värde.

Kombinerar validering, penningomvandling, silverpris och berakning.
Hålls utanför app.py så att logiken kan testas separat.
"""

from datetime import date

from berakning import berakna_total_varde
from penningar import PENNINGAR_PER_VALÖR, till_penningar
from validering import validera_vikt
from webscraping import get_silver_price_per_gram

# Rimligt intervall för svenska mynts präglingsår
MINSTA_ARTAL = 1000
STORSTA_ARTAL = 2026
STANDARD_BAS_AR = date.today().year

def _validera_valor(valor):
    """Accepterar 'Daler', 'daler', 'Öre', 'öre' osv."""
    nyckel = str(valor or "").strip().lower()
    if nyckel not in PENNINGAR_PER_VALÖR:
        giltiga = ", ".join(n.capitalize() for n in PENNINGAR_PER_VALÖR)
        raise ValueError(
            f"Ogiltig valör: '{valor}'. Giltiga valörer: {giltiga}."
        )
    return nyckel


def _validera_artal(artal):
    """Validerar präglingsår (inte ålder).

    OBS: validering.validera_alder validerar ålder 0–550 år och passar därför
    inte för 'artal' som är ett årtal (t.ex. 1654). Därför valideras årtalet här.
    """
    try:
        ar = int(artal)
    except (TypeError, ValueError) as exc:
        raise ValueError("Årtal måste vara ett heltal.") from exc
    if ar < MINSTA_ARTAL or ar > STORSTA_ARTAL:
        raise ValueError(
            f"Årtal måste vara mellan {MINSTA_ARTAL} och {STORSTA_ARTAL}."
        )
    return ar


def berakna_myntvarde(valor, artal, vikt):
    """Beräknar värdet för ett mynt utifrån valör, årtal och vikt.

    Args:
        valor: Valörnamn, t.ex. "Daler", "Mark" eller "Penning".
        artal: Präglingsår, t.ex. 1654.
        vikt: Vikt i gram.

    Returns:
        dict med 'totalt_varde' samt ingående värden (bra för visning/felsökning).
    """
    valor_nyckel = _validera_valor(valor)
    artal_int = _validera_artal(artal)
    vikt_float = validera_vikt(vikt)

    # Hur många penningar motsvarar ETT mynt av vald valör?
    penning_varde = till_penningar(**{valor_nyckel: 1})

    kurs = get_silver_price_per_gram()
    if kurs is None:
        raise ValueError(
            "Kunde inte hämta silverpriset just nu. Försök igen senare."
        )

    totalt = berakna_total_varde(
        antal=1,               # formuläret frågar inte efter antal
        kurs=kurs,
        vikt=vikt_float,
        alder=artal_int,       # berakning.py förväntar sig präglingsår
        penning=penning_varde,
        bas_ar=STANDARD_BAS_AR,
    )

    return {
        "valor": valor_nyckel.capitalize(),
        "artal": artal_int,
        "vikt": vikt_float,
        "penning": penning_varde,
        "silverpris_sek_per_gram": kurs,
        "totalt_varde": totalt,
    }