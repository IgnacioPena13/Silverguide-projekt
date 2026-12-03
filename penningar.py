PENNINGAR_PER_VALÖR = {
    "daler": 768,
    "mark": 192,
    "ferding": 48,
    "öre": 24,
    "örtug": 8,
    "fyrk": 6,
    "penning": 1,
}


def till_penningar(daler=0, mark=0, ferding=0, öre=0, örtug=0, fyrk=0, penning=0):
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
    for namn, värde in valörer.items():
        if värde is None or (isinstance(värde, str) and värde.strip() == ""):
            antal = 0
        else:
            antal = int(värde)
        if antal < 0:
            raise ValueError(f"Antal för {namn} kan inte vara negativt (fick {antal}).")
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
