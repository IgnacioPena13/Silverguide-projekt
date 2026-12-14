"""Orkestrerar beräkningen av ett mynts värde.

Kombinerar validering, penningomvandling, silverpris och berakning.
Hålls utanför app.py så att logiken kan testas separat.
"""

from berakning import berakna_total_varde
from cache import cached_silver_price
from myntvikter import MYNTVIKTER
from penningar import till_penningar
from validering import *


def hamta_vikt(valor_nyckel):
    """Slår upp silvervikten (gram per mynt) för en valör."""
    vikt = MYNTVIKTER.get(valor_nyckel.lower())
    if vikt is None:
        raise ValueError(f"Ingen vikt finns registrerad för valören {valor_nyckel}.")
    return vikt


def berakna_myntvarde(valor, artal, antal=1):
    """Beräknar värdet för en myntgrupp (antal mynt av samma valör och årtal).

    Args:
        valor: Valörnamn, t.ex. "Daler", "Mark" eller "Penning".
        artal: Präglingsår, t.ex. 1654.
        antal: Antal mynt.

    Returns:
        dict med 'totalt_varde' samt ingående värden (bra för visning/felsökning).
    """
    valor_nyckel = validera_valor(valor)
    artal_int = validera_artal(artal)
    antal_int = 1 if antal is None else validera_antal(antal)
    vikt = hamta_vikt(valor_nyckel)

    # Hur många penningar motsvarar ETT mynt av vald valör?
    penning_varde = till_penningar(**{valor_nyckel: 1})

    kurs = cached_silver_price()
    if kurs is None:
        raise ValueError("Kunde inte hämta silverpriset just nu. Försök igen senare.")

    totalt = berakna_total_varde(
        antal=antal_int,
        kurs=kurs,
        vikt=vikt,
        alder=artal_int,  # berakning.py förväntar sig präglingsår
        bas_ar=STANDARD_BAS_AR,
    )

    # Samma basår som i berakna_total_varde, så att siffrorna alltid stämmer
    alderspaslag = (STANDARD_BAS_AR - artal_int) * 10
    metallvarde = totalt - alderspaslag

    total_vikt = round(vikt_float * antal_int, 3)

    return {
        "valor": valor_nyckel.capitalize(),
        "artal": artal_int,
        "antal": antal_int,
        "vikt": vikt,
        "penning": penning_varde,
        "silverpris_sek_per_gram": kurs,
        "totalt_varde": totalt,
        "alderspaslag": alderspaslag,
        "metallvarde": metallvarde,
    }


def berakna_myntgrupper(grupper):
    """Beräknar värdet för varje myntgrupp och summerar dem.

    Args:
        grupper: lista av dicts med nycklarna valor, artal, antal.

    Returns:
        dict med varje grupps resultat, totalsumman och silverpriset.
    """
    if not grupper:
        raise ValueError("Lägg till minst en myntgrupp.")

    resultat = [berakna_myntvarde(**grupp) for grupp in grupper]
    total = sum(r["totalt_varde"] for r in resultat)

    return {
        "grupper": resultat,
        "total": round(total, 2),
        "silverpris": resultat[0]["silverpris_sek_per_gram"],
    }
