"""Orkestrerar beräkningen av ett mynts värde.

Kombinerar validering, penningomvandling, silverpris och berakning.
Hålls utanför app.py så att logiken kan testas separat.
"""
from datetime import date
from berakning import berakna_total_varde
from penningar import till_penningar
from validering import *
from cache import cached_silver_price


def berakna_myntvarde(valor, artal, vikt, antal=1):
    """Beräknar värdet för ett mynt utifrån valör, årtal och vikt.

    Args:
        valor: Valörnamn, t.ex. "Daler", "Mark" eller "Penning".
        artal: Präglingsår, t.ex. 1654.
        vikt: Vikt i gram.
        antal: Antal mynt

    Returns:
        dict med 'totalt_varde' samt ingående värden (bra för visning/felsökning).
    """
    valor_nyckel = validera_valor(valor)
    artal_int = validera_artal(artal)
    vikt_float = validera_vikt(vikt)
    antal_int = 1 if antal is None else validera_antal(antal)

    # Hur många penningar motsvarar ETT mynt av vald valör?
    penning_varde = till_penningar(**{valor_nyckel: 1})

    kurs = cached_silver_price()
    if kurs is None:
        raise ValueError("Kunde inte hämta silverpriset just nu. Försök igen senare.")

    totalt = berakna_total_varde(
        antal=antal_int,  # formuläret frågar nu efter
        kurs=kurs,
        vikt=vikt_float,
        alder=artal_int,  # berakning.py förväntar sig präglingsår
        bas_ar=STANDARD_BAS_AR,
    )
    
    alderspaslag = (date.today().year - artal_int) * 10
    
    metallvärde = totalt - alderspaslag

    total_vikt = round(vikt_float * antal_int, 3)

    return {
        "valor": valor_nyckel.capitalize(),
        "artal": artal_int,
        "antal": antal_int,
        "vikt": vikt_float,
        "penning": penning_varde,
        "silverpris_sek_per_gram": kurs,
        "totalt_varde": round(totalt, 2),
        'alderspaslag': alderspaslag,
        'metallvarde': round(metallvärde, 2),
        'total_vikt': total_vikt
    }
