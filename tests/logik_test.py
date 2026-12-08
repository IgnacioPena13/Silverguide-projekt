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
