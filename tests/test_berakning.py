from berakning import berakna_total_varde


def test_grundberakning():
    assert berakna_total_varde(1, 10, 5, 2026) == 50.0


def test_flera_mynt():
    assert berakna_total_varde(3, 10, 5, 2026) == 150.0


def test_alderspaslag():
    assert berakna_total_varde(1, 10, 5, 2000) == 310.0
