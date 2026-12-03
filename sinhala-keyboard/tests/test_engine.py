import pytest

from sinhala_keyboard.engine import Composer, transliterate

CASES = [
    ("ammaa", "අම්මා"),
    ("thaaththaa", "තාත්තා"),
    ("mama", "මම"),
    ("Mama", "මම"),
    ("oyaa", "ඔයා"),
    ("api", "අපි"),
    ("gedhara", "ගෙදර"),
    ("gedara", "ගෙදර"),
    ("kohomadha", "කොහොමද"),
    ("yanawaa", "යනවා"),
    ("iskoole", "ඉස්කෝලෙ"),
    ("kauda", "කවුද"),
    ("aiyaa", "අයියා"),
    ("Ai", "ඇයි"),
    ("lankaawa", "ලංකාව"),
    ("sixhala", "සිංහල"),
    ("kramaya", "ක්‍රමය"),
    ("prashnaya", "ප්‍රශ්නය"),
    ("shrii", "ශ්‍රී"),
    ("vidyaava", "විද්‍යාව"),
    ("sathya", "සත්\u200dය"),
    ("kRshikarmaya", "කෘශිකර්මය"),
    ("hannda", "හඳ"),
    ("nnbuva", "ඹුව"),
    ("Lamayaa", "ළමයා"),
    ("kaNa", "කණ"),
    ("Dharmaya", "ධර්මය"),
    ("ganga", "ගංග"),
    ("Anga", "ඇංග"),
    ("GNaanaya", "ඥානය"),
    ("k", "ක්"),
]


@pytest.mark.parametrize("latin,sinhala", CASES)
def test_words(latin, sinhala):
    assert transliterate(latin) == sinhala


def apply(screen, edit):
    backspaces, text = edit
    if backspaces:
        screen = screen[:-backspaces]
    return screen + text


def test_composer_types_word_key_by_key():
    c = Composer()
    screen = ""
    for ch in "thaaththaa":
        screen = apply(screen, c.type_char(ch))
    assert screen == "තාත්තා"


def test_composer_backspace_undoes_latin_keys():
    c = Composer()
    screen = ""
    for ch in "kaa":
        screen = apply(screen, c.type_char(ch))
    assert screen == "කා"
    screen = apply(screen, c.backspace())
    assert screen == "ක"
    screen = apply(screen, c.backspace())
    assert screen == "ක්"
    screen = apply(screen, c.backspace())
    assert screen == ""
    assert c.backspace() is None


def test_reset_starts_a_new_word():
    c = Composer()
    screen = ""
    for ch in "mama":
        screen = apply(screen, c.type_char(ch))
    c.reset()
    screen += " "
    for ch in "oyaa":
        screen = apply(screen, c.type_char(ch))
    assert screen == "මම ඔයා"
