def validera_antal(varde):
    try:
        antal = int(varde)
    except (TypeError, ValueError):
        raise ValueError("Antal måste vara ett heltal")
    if antal < 0:
        raise ValueError("Antal kan inte vara negativt")
    return antal


Min_alder = 0
Max_alder = 550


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
