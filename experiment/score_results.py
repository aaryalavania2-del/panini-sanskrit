"""Recompute Tables 6 and 7 from the raw model log (sandhi_results_raw.csv).

Strict:  the output equals the expected IAST form; spaces are ignored.
Lenient: as strict, also ignoring diacritics, letter case and punctuation.
Exact:   the output equals the expected form, spaces included.
"""
import csv
import unicodedata
from pathlib import Path


def strict(s):
    return "".join(unicodedata.normalize("NFC", s).split())


def lenient(s):
    return "".join(c for c in unicodedata.normalize("NFD", s).lower() if c.isalpha())


def load(path=Path(__file__).parent / "sandhi_results_raw.csv"):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        e, o = r["expected"], r["llm_output"]
        r["exact"] = unicodedata.normalize("NFC", e) == unicodedata.normalize("NFC", o)
        r["strict"] = strict(e) == strict(o)
        r["lenient"] = lenient(e) == lenient(o)
    return rows


if __name__ == "__main__":
    rows = load()
    print(f"{'category':<11}{'n':>4}{'strict':>14}{'lenient':>14}{'exact':>14}")
    for cat in ("vowel", "consonant", "visarga", "TOTAL"):
        g = [r for r in rows if cat in (r["category"], "TOTAL")]
        cells = "".join(
            f"{sum(r[k] for r in g):>5} ({100 * sum(r[k] for r in g) / len(g):4.1f}%)"
            for k in ("strict", "lenient", "exact"))
        print(f"{cat:<11}{len(g):>4}{cells}")
    tok = [sum(int(r[k]) for r in rows) for k in ("input_tokens", "output_tokens")]
    print(f"tokens: input {tok[0]:,}, output {tok[1]:,}, mean {sum(tok) / len(rows):.1f}")
    print(f"distinct rule labels: {len({r['panini_rule'] for r in rows})}")
