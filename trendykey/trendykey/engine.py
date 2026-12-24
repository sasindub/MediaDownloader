"""Singlish to Sinhala Unicode transliteration.

The engine is pure Python with no platform code, so it can be tested
anywhere. ``transliterate`` turns a whole Latin word into Sinhala, and
``Composer`` keeps track of what has already been typed on screen so the
keyboard hook only has to send the difference (a few backspaces plus the
new tail) after every key press.
"""

HAL = "්"   # ් (al-lakuna / virama)
ZWJ = "‍"   # joins ් with ය / ර for yansaya and rakaransaya

# key: (independent vowel, vowel sign used after a consonant)
VOWELS = {
    "a": ("අ", ""),
    "aa": ("ආ", "ා"),
    "A": ("ඇ", "ැ"),
    "ae": ("ඇ", "ැ"),
    "Aa": ("ඈ", "ෑ"),
    "AA": ("ඈ", "ෑ"),
    "aee": ("ඈ", "ෑ"),
    "i": ("ඉ", "ි"),
    "ii": ("ඊ", "ී"),
    "u": ("උ", "ු"),
    "uu": ("ඌ", "ූ"),
    "e": ("එ", "ෙ"),
    "ee": ("ඒ", "ේ"),
    "ei": ("ඓ", "ෛ"),
    "o": ("ඔ", "ො"),
    "oo": ("ඕ", "ෝ"),
    "ou": ("ඖ", "ෞ"),
    "R": ("ඍ", "ෘ"),
    "RR": ("ඎ", "ෲ"),
}

CONSONANTS = {
    "k": "ක", "kh": "ඛ", "K": "ඛ",
    "g": "ග", "gh": "ඝ", "G": "ඝ",
    "nng": "ඟ",
    "ch": "ච", "c": "ච", "Ch": "ඡ", "C": "ඡ",
    "j": "ජ", "jh": "ඣ", "J": "ඣ",
    "KN": "ඤ", "GN": "ඥ", "nnj": "ඦ",
    "t": "ට", "T": "ඨ",
    "D": "ඩ", "DH": "ඪ",
    "N": "ණ", "nnD": "ඬ",
    "th": "ත", "Th": "ථ",
    "d": "ද", "dh": "ද", "Dh": "ධ",
    "n": "න", "nnd": "ඳ",
    "p": "ප", "P": "ඵ", "ph": "ඵ",
    "b": "බ", "B": "භ", "bh": "භ",
    "m": "ම", "nnb": "ඹ",
    "y": "ය", "r": "ර",
    "l": "ල", "L": "ළ",
    "v": "ව", "w": "ව",
    "sh": "ශ", "Sh": "ෂ", "S": "ෂ",
    "s": "ස", "h": "හ", "f": "ෆ",
}

SPECIALS = {
    "x": "ං",   # anusvara (binduwa)
    "H": "ඃ",   # visarga
}

_TABLE = {}
_TABLE.update({k: ("V", v) for k, v in VOWELS.items()})
_TABLE.update({k: ("C", v) for k, v in CONSONANTS.items()})
_TABLE.update({k: ("S", v) for k, v in SPECIALS.items()})
_MAX_KEY = max(len(k) for k in _TABLE)

# After a vowel, a bare "i" or "u" is written with a glide, which is how
# people actually spell these words: kauda -> කවුද, aiyaa -> අයියා.
_GLIDES = {"i": "ය", "ii": "ය", "u": "ව", "uu": "ව"}

# "n" right before these is written as binduwa: lankaawa -> ලංකාව.
_BINDU_BEFORE = {"ක", "ඛ", "ග", "ඝ"}


def tokenize(text):
    """Split Latin text into (kind, value, key) tuples by longest match.

    Unknown characters come back as ("O", char, char). Capital letters
    that have no meaning of their own fall back to the lowercase key, so
    "Mama" still gives මම.
    """
    tokens = []
    i = 0
    n = len(text)
    while i < n:
        found = None
        for size in range(min(_MAX_KEY, n - i), 0, -1):
            chunk = text[i:i + size]
            if chunk in _TABLE:
                found = chunk
                break
            lowered = chunk[0].lower() + chunk[1:]
            if lowered != chunk and lowered in _TABLE:
                found = lowered
                break
        if found is None:
            tokens.append(("O", text[i], text[i]))
            i += 1
        else:
            kind, value = _TABLE[found]
            tokens.append((kind, value, found))
            i += len(found)
    return tokens


def transliterate(text):
    """Convert a Singlish string to Sinhala Unicode."""
    out = []
    # prev is "C" while a consonant is waiting for its vowel (it will get
    # a hal if none comes), "V" right after a vowel, otherwise None.
    prev = None
    for kind, value, key in tokenize(text):
        if kind == "C":
            if prev == "C":
                last = out[-1]
                if value in ("ය", "ර") and last not in ("ය", "ර"):
                    out.append(HAL + ZWJ)          # yansaya / rakaransaya
                elif last == "න" and value in _BINDU_BEFORE:
                    out[-1] = "ං"
                else:
                    out.append(HAL)
            out.append(value)
            prev = "C"
        elif kind == "V":
            independent, sign = VOWELS[key]
            if prev == "C":
                out.append(sign)
            elif prev == "V" and key in _GLIDES:
                out.append(_GLIDES[key] + sign)
            else:
                out.append(independent)
            prev = "V"
        else:
            if prev == "C":
                out.append(HAL)
            out.append(value)
            prev = None
    if prev == "C":
        out.append(HAL)
    return "".join(out)


class Composer:
    """Tracks the word being typed and works out the screen edits.

    Every method that changes the word returns ``(backspaces, text)``:
    delete that many characters before the caret, then type ``text``.
    """

    MAX_WORD = 48

    def __init__(self):
        self.buffer = ""
        self.shown = ""

    def reset(self):
        self.buffer = ""
        self.shown = ""

    def _render(self):
        new = transliterate(self.buffer)
        common = 0
        limit = min(len(new), len(self.shown))
        while common < limit and new[common] == self.shown[common]:
            common += 1
        edit = (len(self.shown) - common, new[common:])
        self.shown = new
        return edit

    def type_char(self, ch):
        if len(self.buffer) >= self.MAX_WORD:
            self.reset()
        self.buffer += ch
        return self._render()

    def backspace(self):
        """Undo the last Latin key. Returns None when there is no word,
        meaning the real Backspace key should go through untouched."""
        if not self.buffer:
            return None
        self.buffer = self.buffer[:-1]
        return self._render()
