"""Consistency check: the headline numbers must appear in the files that quote them.
Usage: python tools/check_numbers.py   (exit 1 on any miss; deck PDF checked if pdftotext exists)"""
import subprocess, sys
NEED = {
    "README.md": ["1131 / 1131", "1346 / 1346", "2792 / 2792", "1270 / 1270", "1260 / 1260", "176 / 176"],
    "docs/VALIDATION.md": ["1131 / 1131", "1270 / 1270", "1260 / 1260", "2792", "788 / 788", "953", "1051"],
    "docs/SLD_DOMAIN.md": ["382 / 382", "788 / 788", "458"],
    "docs/REQUIREMENTS_TRACEABILITY.md": ["1-4", "11:55 PM"],
}
DECK = "deck/IsoFactory_Innodata_IDEA_SUBMISSION.pdf"
DECK_NEED = ["1131", "1346", "2792", "1260", "1131/1131", "57 pass"]
DECK_BAN = ["49 pass", "CI build pending", "private until", "90.4"]
bad = 0
for f, keys in NEED.items():
    t = open(f, encoding="utf-8").read()
    for k in keys:
        if k not in t:
            print("MISSING", f, k); bad += 1
try:
    t = subprocess.run(["pdftotext", DECK, "-"], capture_output=True, text=True).stdout
    for k in DECK_NEED:
        if k not in t: print("MISSING deck", k); bad += 1
    for k in DECK_BAN:
        if k in t: print("STALE deck", k); bad += 1
except FileNotFoundError:
    print("pdftotext not found, deck not checked")
print("ok" if not bad else f"{bad} problem(s)"); sys.exit(1 if bad else 0)
