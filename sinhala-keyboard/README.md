# Sinhala Keyboard (Singlish → සිංහල)

Windows පරිගණකයේ ඕනම තැනක (Browser, LinkedIn, Facebook, Word, Notepad, WhatsApp Desktop) Singlish වලින් ටයිප් කරද්දී සිංහල Unicode අකුරු වැටෙන tray app එකක්.

`ammaa` ටයිප් කළාම `අම්මා` වැටෙනවා. `kohomadha` ටයිප් කළාම `කොහොමද` වැටෙනවා.

## ඉන්ස්ටෝල් කරන විදිය

1. GitHub repo එකේ **Actions** ටැබ් එකට යන්න, **Sinhala Keyboard** workflow එකේ අලුත්ම සාර්ථක run එක open කරන්න.
2. පහළ **Artifacts** යටතේ තියෙන `SinhalaKeyboard-Windows` download කරලා zip එක extract කරන්න.
3. `SinhalaKeyboard.exe` double click කරන්න. Windows SmartScreen පෙන්නුවොත් **More info → Run anyway**.
4. Taskbar එකේ දකුණු පැත්තේ රතු පාට **සි** icon එක පේනවා. දැන් ඕනම තැනක ටයිප් කරන්න.
5. Windows on වෙද්දීම start වෙන්න නම් icon එක right click කරලා **Start with Windows** තෝරන්න.

### සිංහල / English මාරු කරන්න

* **Alt + `** (Esc යටින් තියෙන key එක) ඔබන්න, නැත්නම්
* Tray icon එක double click කරන්න.

රතු **සි** = සිංහල, අළු **EN** = English.

## ටයිප් කරන විදිය

### ස්වර

| ටයිප් කරන්න | ලැබෙන්නේ | උදාහරණ |
|---|---|---|
| a / aa | අ / ආ | `amma` → අම්ම, `kaa` → කා |
| A / Aa | ඇ / ඈ | `Ai` → ඇයි, `kAama` → කෑම |
| ae / aee | ඇ / ඈ | `gae` → ගැ |
| i / ii | ඉ / ඊ | `api` → අපි |
| u / uu | උ / ඌ | `uDa` → උඩ |
| e / ee | එ / ඒ | `ee` → ඒ |
| o / oo | ඔ / ඕ | `oyaa` → ඔයා |
| ei / ou | ඓ / ඖ | `vei` → වෛ |
| R / RR | ඍ / ඎ (ෘ / ෲ) | `kRShi` → කෘෂි |

ස්වරයකට පස්සේ එන `i` සහ `u` ස්වයංක්‍රීයව `යි` / `වු` වෙනවා: `kauda` → කවුද, `aiyaa` → අයියා, `mokadai` → මොකදයි.

### ව්‍යඤ්ජන

| ටයිප් කරන්න | ලැබෙන්නේ | ටයිප් කරන්න | ලැබෙන්නේ |
|---|---|---|---|
| k | ක | kh / K | ඛ |
| g | ග | gh / G | ඝ |
| ch / c | ච | Ch / C | ඡ |
| j | ජ | jh / J | ඣ |
| t | ට | T | ඨ |
| D | ඩ | DH | ඪ |
| th | ත | Th | ථ |
| d / dh | ද | Dh | ධ |
| n | න | N | ණ |
| p | ප | ph / P | ඵ |
| b | බ | bh / B | භ |
| m | ම | y | ය |
| r | ර | l | ල |
| L | ළ | v / w | ව |
| s | ස | sh | ශ |
| Sh / S | ෂ | h | හ |
| f | ෆ | KN | ඤ |
| GN | ඥ | x | ං |
| H | ඃ | | |

### සඤ්ඤක අකුරු

| ටයිප් කරන්න | ලැබෙන්නේ | උදාහරණ |
|---|---|---|
| nng | ඟ | `nnga` → ඟ |
| nnd | ඳ | `hannda` → හඳ |
| nnD | ඬ | `kannDa` → කඬ |
| nnb | ඹ | `annba` → අඹ |
| nnj | ඦ | |

### ස්වයංක්‍රීයව වෙන දේවල්

* **යංශය**: `vidyaava` → විද්‍යාව, `sathya` → සත්‍ය
* **රකාරාංශය**: `kramaya` → ක්‍රමය, `prashnaya` → ප්‍රශ්නය, `shrii` → ශ්‍රී
* **බින්දුව**: `k` හෝ `g` වලට කලින් එන `n` → ං. `lankaawa` → ලංකාව, `ganga` → ගංග. වෙන තැනකට `x`: `sixhala` → සිංහල
* **හල් කිරීම**: ස්වරයක් නැති ව්‍යඤ්ජනයට `්` වැටෙනවා: `amma` → අම්ම

### Backspace

වචනය ටයිප් කරද්දී Backspace එකෙන් අන්තිමට ගහපු ඉංග්‍රීසි අකුර අයින් වෙනවා: `kaa` ගහලා Backspace ගැහුවොත් `කා` → `ක`.

Space, Enter, ඉලක්කම්, punctuation, mouse click එකක්, නැත්නම් window මාරු කිරීමකින් වචනය ඉවර වෙනවා.

## Source එකෙන් run කරන්න

```powershell
cd sinhala-keyboard
pip install -r requirements.txt
python main.py
```

Tests:

```powershell
pip install pytest
python -m pytest tests
python tests/e2e_windows.py
```

## දැනගන්න ඕන දේවල්

* Administrator විදියට run වෙන apps වල වැඩ කරන්න මේ app එකත් Administrator විදියට run කරන්න ඕන (Windows ආරක්ෂක සීමාවක්).
* Keyboard hook එකක් පාවිච්චි කරන නිසා සමහර antivirus මේ `.exe` එක සැක කරන්න පුළුවන්. Code එක සම්පූර්ණයෙන්ම මේ folder එකේ තියෙනවා, ඕනම කෙනෙකුට බලන්න පුළුවන්.
* US English keyboard layout එකට හදලා තියෙන්නේ.

## ව්‍යුහය

```
sinhala-keyboard/
  main.py                      app එක පටන් ගන්න තැන
  sinhala_keyboard/engine.py   Singlish → සිංහල නීති (platform එකක් ඕන නැහැ)
  sinhala_keyboard/win_hook.py Windows keyboard hook සහ Unicode ටයිප් කිරීම
  sinhala_keyboard/app.py      Tray icon සහ menu
  tests/                       Engine tests සහ Windows typing test
```

Sasindu Bandara
Follow for more
