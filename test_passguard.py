import hashlib
from unittest.mock import patch

import pytest
import requests

from passguard import breach_count, check, make_passphrase


@pytest.mark.parametrize("password, expected", [
    ("cat", "Weak"),
    ("Password-1234", "Weak"),
    ("Ilovemom123A", "Weak"),
    ("purpletrainwindow7", "Medium"),
    ("Purple-Train-7", "Strong"),
])
def test_rating(password, expected):
    assert check(password)[4] == expected


def test_all_rules_pass():
    assert check("Purple-Train-7")[1] == 5


def test_entropy_of_short_password():
    assert round(check("Cat7")[2]) == 24


def test_repeated_characters_warn():
    assert any("Repeats" in w for w in check("Purple-Trainnn-7")[3])


def test_breach_found():
    suffix = hashlib.sha1(b"made-up").hexdigest().upper()[5:]
    with patch("passguard.requests.get") as get:
        get.return_value.text = f"{suffix}:42"
        assert breach_count("made-up") == 42


def test_breach_not_found():
    with patch("passguard.requests.get") as get:
        get.return_value.text = "0" * 35 + ":3"
        assert breach_count("made-up") == 0


def test_breach_timeout():
    with patch("passguard.requests.get", side_effect=requests.Timeout):
        assert breach_count("made-up") is None


def test_passphrase_has_chosen_number_of_words():
    words = [f"word{i}" for i in range(1000)]
    parts = make_passphrase(words, 6).split("-")
    assert len(parts) == 6 and all(w in words for w in parts)


def test_passphrase_rejects_small_list():
    with pytest.raises(ValueError):
        make_passphrase(["one", "two"])


@pytest.mark.parametrize("password, expected", [
    ("maple-orbit-candle-river-stone", "Strong"),
    ("maple maple maple maple", "Medium"),
    ("password-orbit-candle-river", "Medium"),
])
def test_passphrase_rating(password, expected):
    assert check(password)[4] == expected