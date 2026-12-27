import pytest

from app.config import read_limit


@pytest.mark.parametrize("raw", [None, "", "   ", "abc", "1.5", "0", "-5"])
def test_read_limit_falls_back_to_default_for_missing_or_invalid_values(monkeypatch, raw):
    if raw is None:
        monkeypatch.delenv("SOME_LIMIT", raising=False)
    else:
        monkeypatch.setenv("SOME_LIMIT", raw)
    assert read_limit("SOME_LIMIT", 123) == 123


@pytest.mark.parametrize("raw,expected", [("1", 1), ("  4096 ", 4096), ("+7", 7)])
def test_read_limit_accepts_positive_integers_with_surrounding_whitespace(monkeypatch, raw, expected):
    monkeypatch.setenv("SOME_LIMIT", raw)
    assert read_limit("SOME_LIMIT", 123) == expected
