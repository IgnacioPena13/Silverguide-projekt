from datetime import date

from penningar import PENNINGAR_PER_VALÖR

# Rimligt intervall för svenska mynts präglingsår
Min_alder = 0
Max_alder = 550

MINSTA_ARTAL = 1000
STORSTA_ARTAL = date.today().year
STANDARD_BAS_AR = date.today().year


def validera_valor(valor):
    """Accepterar 'Daler', 'daler', 'Öre', 'öre' osv."""
    nyckel = str(valor or "").strip().lower()
    if nyckel not in PENNINGAR_PER_VALÖR:
        giltiga = ", ".join(n.capitalize() for n in PENNINGAR_PER_VALÖR)
        raise ValueError(f"Ogiltig valör: '{valor}'. Giltiga valörer: {giltiga}.")
    return nyckel


def validera_artal(artal):
    """Validerar präglingsår (inte ålder).

    OBS: validering.validera_alder validerar ålder 0–550 år och passar därför
    inte för 'artal' som är ett årtal (t.ex. 1654). Därför valideras årtalet här.
    """
    try:
        ar = int(artal)
    except (TypeError, ValueError) as exc:
        raise ValueError("Årtal måste vara ett heltal.") from exc
    if ar < MINSTA_ARTAL or ar > STORSTA_ARTAL:
        raise ValueError(f"Årtal måste vara mellan {MINSTA_ARTAL} och {STORSTA_ARTAL}.")
    return ar


def validera_antal(varde):
    try:
        antal = int(varde)
    except (TypeError, ValueError):
        raise ValueError("Antal måste vara ett heltal")
    if antal < 0:
        raise ValueError("Antal kan inte vara negativt")
    return antal


def validera_alder(varde):
    try:
        alder = int(varde)
    except (TypeError, ValueError):
        raise ValueError("Myntens ålder måste vara ett heltal")
    if alder < Min_alder or alder > Max_alder:
        raise ValueError(
            f"Myntens ålder måste vara mellan {Min_alder} och {Max_alder} år"
        )
    return alder


def validera_vikt(varde):
    try:
        vikt = float(varde)
    except (TypeError, ValueError):
        raise ValueError("Vikt måste vara ett tal")
    if vikt <= 0:
        raise ValueError("Vikt måste vara större än 0")
    return vikt


giltig_valuta = ["SEK"]


def validera_valuta(varde):
    valuta = str(varde).strip().upper()
    if valuta not in giltig_valuta:
        raise ValueError("Ogiltig valutakod. Valutan måste vara svenska kronor (SEK)")
    return valuta
