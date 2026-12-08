PENNINGAR_PER_VALÖR = {
    "daler": 768,
    "mark": 192,
    "ferding": 48,
    "öre": 24,
    "örtug": 8,
    "fyrk": 6,
    "penning": 1,
}


def _tolka_heltal(valör_namn, råvärde):
    if råvärde is None:
        return 0
    if isinstance(råvärde, bool):
<<<<<<< HEAD
        raise TypeError(
            f"Ogiltigt värde för {valör_namn}: booleskt värde ({råvärde}) stöds inte."
        )
    if isinstance(råvärde, float):
        raise TypeError(
            f"Ogiltigt värde för {valör_namn}: ange ett heltal, inte ett flyttal ({råvärde})."
        )
=======
        raise TypeError(f"Ogiltigt värde för {valör_namn}: booleskt värde ({råvärde}) stöds inte.")
    if isinstance(råvärde, float):
        raise TypeError(f"Ogiltigt värde för {valör_namn}: ange ett heltal, inte ett flyttal ({råvärde}).")
>>>>>>> origin/main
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
<<<<<<< HEAD
        raise TypeError(
            f"Ogiltigt värde för {valör_namn}: förväntade ett heltal, fick {type(råvärde).__name__}."
        )
=======
        raise TypeError(f"Ogiltigt värde för {valör_namn}: förväntade ett heltal, fick {type(råvärde).__name__}.")
>>>>>>> origin/main

    if antal < 0:
        raise ValueError(
            f"Antal för {valör_namn} kan inte vara negativt (fick {antal})."
        )
    return antal


def till_penningar(
    daler=0, mark=0, ferding=0, öre=0, örtug=0, fyrk=0, penning=0, **okända_valörer
):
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
    }
    totalt = 0
    for namn, råvärde in valörer.items():
        antal = _tolka_heltal(namn, råvärde)
        totalt += antal * PENNINGAR_PER_VALÖR[namn]
    return totalt


def fran_penningar(penningar):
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
