import pytest

from penningar import silvervikt_per_mynt, till_penningar


def test_skilling_och_riksdaler_i_penningar():
    assert till_penningar(skilling=1) == 16
    assert till_penningar(skilling=24) == till_penningar(öre=16)
    assert till_penningar(riksdaler=1) == till_penningar(daler=1) == 768


def test_silvervikt_per_mynt():
    assert silvervikt_per_mynt("daler") == pytest.approx(24.83, rel=1e-3)
    assert silvervikt_per_mynt("riksdaler") == pytest.approx(24.83, rel=1e-3)
    assert silvervikt_per_mynt("mark") == pytest.approx(6.208, rel=1e-3)
    assert silvervikt_per_mynt("skilling") == pytest.approx(0.517, rel=1e-3)
