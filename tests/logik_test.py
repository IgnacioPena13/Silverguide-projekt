import pytest

from penningar import fran_penningar, till_penningar


def test_en_daler():
    assert till_penningar(daler=1) == 768


def test_en_mark():
    assert till_penningar(mark=1) == 192


def test_en_ferding():
    assert till_penningar(ferding=1) == 48


def test_en_öre():
    assert till_penningar(öre=1) == 24


def test_en_örtug():
    assert till_penningar(örtug=1) == 8


def test_en_fyrk():
    assert till_penningar(fyrk=1) == 6


def test_en_pening():
    assert till_penningar(penning=1) == 1


def test_fran_penningar_en_daler():
    assert fran_penningar(768)["daler"] == 1


def test_kombination_mynt():
    assert till_penningar(mark=1, örtug=1, penning=1) == 201


def test_noll():
    assert till_penningar() == 0


def test_negativ_ska_ge_fel():
    with pytest.raises(ValueError):
        till_penningar(öre=-1)


def test_fran_penningar_negativt_ska_ge_fel():
    with pytest.raises(ValueError):
        fran_penningar(-1)


def test_decimal_ska_ge_fel():
    with pytest.raises(ValueError):
        till_penningar(daler=2.5)


def test_text_ska_ge_fel():
    with pytest.raises(ValueError):
        till_penningar(mark="abc")


def test_bool_ska_ge_fel():
    with pytest.raises(ValueError):
        till_penningar(öre=True)


def test_tom_strang():
    assert till_penningar(daler="") == 0


def test_none():
    assert till_penningar(daler=None) == 0


def test_heltal_som_strang():
    assert till_penningar(daler="2") == 1536


def test_fran_penningar_decimal():
    with pytest.raises(ValueError):
        fran_penningar(2.5)


def test_fran_penningar_text():
    with pytest.raises(ValueError):
        fran_penningar("768")


def test_fran_penningar_bool():
    with pytest.raises(ValueError):
        fran_penningar(True)


def test_okänd_valör():
    with pytest.raises(ValueError, match="Okänd valör"):
        till_penningar(krona=5)


def test_flera_okända_valörer():
    with pytest.raises(ValueError, match="Okänd valör"):
        till_penningar(krona=5, euro=2)
