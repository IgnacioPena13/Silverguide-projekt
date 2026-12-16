"""
Den här filen innehåller information om äldre svenska myntvalörer och deras
inbördes värden. Den används för att omvandla olika valörer till penningar
och tillbaka, samt för att räkna ut hur mycket silver ett mynt innehåller.
"""
PENNINGAR_PER_VALÖR = {
    "daler": 768,
    "mark": 192,
    "ferding": 48,
    "öre": 24,
    "örtug": 8,
    "fyrk": 6,
    "penning": 1,
}

# 1790 års myntordning + riksdaler (1 daler/riksdaler = 48 skilling = 768 penningar)
EXTRA_VALÖRER = {
    "riksdaler": 768,
    "skilling": 16,
}

ALLA_VALÖRER = {**PENNINGAR_PER_VALÖR, **EXTRA_VALÖRER}
SILVERVIKT_DALER_GRAM = 24.83


def silvervikt_per_mynt(valör):
    """Räknar ut silvervikten i gram för ett mynt utifrån 1 daler = 24,83 g."""
    nyckel = str(valör or "").strip().lower()
    if nyckel not in ALLA_VALÖRER:
        raise ValueError(f"Okänd valör: '{valör}'.")
    return (ALLA_VALÖRER[nyckel] / 768) * SILVERVIKT_DALER_GRAM


def _tolka_heltal(valör_namn, råvärde):
    """Kontrollerar att ett angivet värde är ett giltigt heltal och inte är negativt."""
    if råvärde is None:
        return 0
    if isinstance(råvärde, bool):
        raise TypeError(
            f"Ogiltigt värde för {valör_namn}: booleskt värde ({råvärde}) stöds inte."
        )
    if isinstance(råvärde, float):
        raise TypeError(
            f"Ogiltigt värde för {valör_namn}: ange ett heltal, inte ett flyttal ({råvärde})."
        )
    if isinstance(råvärde, int):
        antal = råvärde
    elif isinstance(råvärde, str):
        städad = råvärde.strip()
        if städad == "":
            return 0
        try:
            antal = int(städad)
        except ValueError as exc:
            raise ValueError(
                f"Ogiltigt värde för {valör_namn}: '{råvärde}' är inte ett giltigt heltal."
            ) from exc
    else:
        raise TypeError(
            f"Ogiltigt värde för {valör_namn}: förväntade ett heltal, fick {type(råvärde).__name__}."
        )

    if antal < 0:
        raise ValueError(
            f"Antal för {valör_namn} kan inte vara negativt (fick {antal})."
        )
    return antal


def till_penningar(
    daler=0,
    mark=0,
    ferding=0,
    öre=0,
    örtug=0,
    fyrk=0,
    penning=0,
    skilling=0,
    riksdaler=0,
    **okända_valörer,
):
    """Omvandlar olika myntvalörer till ett gemensamt värde i penningar."""
    if okända_valörer:
        namn = ", ".join(okända_valörer)
        raise ValueError(f"Okänd valör: {namn}.")

    valörer = {
        "daler": daler,
        "mark": mark,
        "ferding": ferding,
        "öre": öre,
        "örtug": örtug,
        "fyrk": fyrk,
        "penning": penning,
        "skilling": skilling,
        "riksdaler": riksdaler,
    }
    totalt = 0
    for namn, råvärde in valörer.items():
        antal = _tolka_heltal(namn, råvärde)
        totalt += antal * ALLA_VALÖRER[namn]
    return totalt


def fran_penningar(penningar):
    """Omvandlar ett totalt antal penningar till motsvarande antal av varje myntvalör."""
    if isinstance(penningar, bool) or not isinstance(penningar, int):
        raise TypeError("Antal penningar måste vara ett heltal.")
    if penningar < 0:
        raise ValueError(f"Antal penningar kan inte vara negativt (fick {penningar}).")

    kvar = penningar
    resultat = {}
    for namn, värde in PENNINGAR_PER_VALÖR.items():
        resultat[namn] = kvar // värde
        kvar = kvar % värde
    return resultat
