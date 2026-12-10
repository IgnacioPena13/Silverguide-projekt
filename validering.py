from penningar import PENNINGAR_PER_VALÖR


def validera_antal(varde):
    try:
        antal = int(varde)
    except (TypeError, ValueError):
        raise ValueError("Antal måste vara ett heltal")
    if antal < 0:
        raise ValueError("Antal kan inte vara negativt")
    return antal

MIN_ARTAL = 1500
MAX_ARTAL = 2026


def validera_alder(varde):
    try:
        artal = int(varde)
    except (TypeError, ValueError):
        raise ValueError("Myntets årtal måste vara ett heltal")
    if artal < MIN_ARTAL or artal > MAX_ARTAL:
        raise ValueError(
            f"Myntets årtal måste vara mellan {MIN_ARTAL} och {MAX_ARTAL}"
        )
    return artal

def validera_vikt(varde):
    try:
        vikt = float(varde)
    except(TypeError, ValueError):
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

def validera_valor(varde):
    valor = str(varde).strip().lower()
    if valor not in PENNINGAR_PER_VALÖR:
        raise ValueError(f"Ogiltig valör: '{varde}'")
    return valor


