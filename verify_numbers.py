"""Recompute the numbers in panini_sanskrit.tex, using the raw log, and check them."""
import sys
from collections import Counter
from math import exp, log2, sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "experiment"))
from score_results import load

tex = (Path(__file__).parent / "panini_sanskrit.tex").read_text(encoding="utf-8")
bad = 0


def check(name, ok, detail=""):
    global bad
    bad += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}")


def quoted(name, text):
    check(name, text in tex, text)


def sci(x):
    m, e = f"{x:.1e}".split("e")
    return rf"{m}\times10^{int(e)}"


for name, c in (("Panini", [1200, 800, 400, 300, 1259]), ("Python", [40, 30, 20, 15, 10, 10])):
    n, h = sum(c), -sum(x / sum(c) * log2(x / sum(c)) for x in c)
    row = f"&{len(c)}&{h:.2f}&{log2(len(c)):.2f}&{100 * h / log2(len(c)):.1f}\\%"
    quoted(f"{name} total", f"{n:,}")
    quoted(f"{name} entropy row", row)
    if name == "Panini":
        for x in c:
            quoted("entropy term", f"{x:,}&{x / n:.4f}&${x / n * log2(x / n):.4f}$")
        quoted("entropy sum", f"{-h:.4f}")

LLM = (1.8e12, 1e12, 405e9)
for chars in (9, 15, 30):
    size = 3959 * chars * 8
    cells = "&".join(f"${sci(p * 16 / size)}$" for p in LLM)
    row = f"{chars}&{size / 8000:.1f}&{cells}"
    quoted(f"sensitivity {chars}", row)
sutras = ["akaḥ savarṇe dīrghaḥ", "ād guṇaḥ", "iko yaṇ aci", "visarjanīyasya saḥ",
          "kupvoḥ ẖkaḫpau ca", "jhalāṃ jaś jhaśi", "stoḥ ścunā ścuḥ", "vṛddhir eci"]
avg = sum(map(len, sutras)) / 8
quoted("eight sutras average length", f"average {avg:.1f} characters")


def wilson(k, n, z=1.959964):
    p, d = k / n, 1 + z * z / n
    c, h = (p + z * z / 2 / n) / d, z * sqrt(p * (1 - p) / n + z * z / 4 / n / n) / d
    return f"{100 * (c - h):.1f}--{100 * (c + h):.1f}"


rows = load()
cats = ("vowel", "consonant", "visarga")
ns = [sum(r["category"] == c for r in rows) for c in cats]
hits = {k: [sum(r[k] for r in rows if r["category"] == c) for c in cats] for k in ("strict", "lenient")}
check("strict scoring agrees with the log's own column",
      all(r["strict"] == (r["correct"] == "True") for r in rows))
for name in ("strict", "lenient"):
    ks, tot = hits[name], sum(hits[name])
    check(f"{name} categories sum", sum(ns) == len(rows) == 153, f"{tot} of {len(rows)}")
    p = tot / 153
    chi = sum((k - n * p) ** 2 / (n * p * (1 - p)) for k, n in zip(ks, ns))
    quoted(f"{name} accuracy", f"{tot} / 153 ({100 * p:.1f}\\%)")
    quoted(f"{name} Wilson", wilson(tot, 153))
    quoted(f"{name} chi2 (2 df)", rf"$\chi^2={chi:.2f}$, $p={exp(-chi / 2):.2f}$")
    for k, n in zip(ks, ns):
        quoted(f"{name} category", f"{k}/{n} ({100 * k / n:.1f}\\%)")
S, L = sum(hits["strict"]), sum(hits["lenient"])
quoted("lenient only", f"{L - S} / 153 ({100 * (L - S) / 153:.1f}\\%)")
quoted("wrong under both", f"{153 - L} / 153 ({100 * (153 - L) / 153:.1f}\\%)")
X = sum(r["exact"] for r in rows)
quoted("exact, spaces included", f"{X}/153 ({100 * X / 153:.1f}\\%)")
rules = Counter(r["panini_rule"] for r in rows)
quoted("distinct rule labels", f"{len(rules)} distinct")
for rule, n in rules.most_common(8):
    quoted("rule count", f"{rule}&{n}&")
quoted("remaining rules", f"remaining {len(rules) - 8} account for the other {153 - sum(n for _, n in rules.most_common(8))}")
inp, out = (sum(int(r[k]) for r in rows) for k in ("input_tokens", "output_tokens"))
quoted("input tokens", f"{inp:,}")
quoted("output tokens", f"{out:,}")
quoted("tokens per query", f"{(inp + out) / 153:.1f}")
quoted("token split", f"{inp / 153:.1f} are the input prompt and {out / 153:.1f}")
body = tex[tex.index("label{tab:sample}"):].split("bottomrule")[0].replace("\\midrule", "").split("\\\\")
log = {(r["word1"], r["word2"]): r for r in rows}
seen = 0
for line in body:
    c = [x.strip() for x in line.split("&")]
    if len(c) == 5 and " + " in c[0]:
        r = log[tuple(c[0].split(" + "))]
        kind = "Correct" if r["strict"] else "Diacritic" if r["lenient"] else "Mismatch"
        want = [r["expected"], r["llm_output"], r["total_tokens"], kind]
        check("Table 8 row", c[1:] == want, c[0])
        seen += 1
check("Table 8 has twelve rows", seen == 12, str(seen))
print("ALL PASS" if not bad else f"{bad} FAILED")
raise SystemExit(bool(bad))
