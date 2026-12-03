def berakna_total_varde(antal, kurs, vikt, alder, penning=1.0, bas_ar=2026):
    """Beräknar totalvärdet för mynt enligt backloggens formel.

    Args:
        antal: Antal mynt.
        kurs: Aktuell växelkurs/pris för vald valuta.
        vikt: Vikt i gram per mynt.
        alder: Myntets präglingsår (t.ex. 1790); används i (bas_ar - alder) * 10.
        penning: Grundvärde för penning (standard 1.0).
        bas_ar: Referensår i formeln (standard 2026).

    Note:
        Ålderspåslaget ((bas_ar - alder) * 10) läggs på en gång per anrop enligt
        nuvarande formel i 1st_backlog.md (inte multiplicerat med antal).

    Returns:
        Beräknat totalvärde som float.
    """
    valutaconvert = kurs * penning
    return float(valutaconvert * antal * vikt + ((bas_ar - alder) * 10))
