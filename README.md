# The Efficiency Gap: Pāṇinian Grammar and Modern Large Language Models

**Aarya Lavania** · [Read the paper (PDF)](panini_sanskrit.pdf)

Pāṇini's *Aṣṭādhyāyī* describes Sanskrit in about 4,000 short rules. Modern large
language models (LLMs) learn language with billions of parameters. This paper asks how
large that gap is, and how well a small LLM handles a task the grammar fully specifies.

## Findings

**1. A small LLM was unreliable on Sanskrit sandhi.** Claude Haiku 4.5 was asked to
join 153 word pairs, without being given the rules. All 153 are covered by roughly 21 governing sūtras.

| Category | n | Strict (IAST, spaces ignored) | Lenient (also ignores diacritics) |
|---|---:|---:|---:|
| Vowel | 63 | 21 (33.3%) | 30 (47.6%) |
| Consonant | 45 | 11 (24.4%) | 24 (53.3%) |
| Visarga | 45 | 19 (42.2%) | 24 (53.3%) |
| **Total** | **153** | **51 (33.3%)** | **78 (51.0%)** |

Average cost: 63.5 tokens per query, about 55.9 of them the prompt. Differences between
categories are not statistically significant.

**2. The LLMs are millions of times larger than the grammar.**

| System | Size (bits) | Relative to Pāṇini |
|---|---:|---:|
| Pāṇini | 285,048 | 1 |
| Python syntax | 15,000 | 0.05 |
| GPT-4 (unofficial parameter estimate) | 2.88 × 10¹³ | 1.0 × 10⁸ |
| Gemini 2.5 (unofficial parameter estimate) | 1.60 × 10¹³ | 5.6 × 10⁷ |
| Llama 3.1 405B | 6.48 × 10¹² | 2.3 × 10⁷ |

The grammar size assumes 9 characters per rule. At 30 characters, the Llama factor is
still about 6.8 million.

**3. Both formal systems spread their rules evenly across types.** Rule-type entropy is
2.13 bits for Pāṇini (91.7% of maximum) and 2.39 bits for Python (92.6%).

## What this does not show

- LLMs encode far more than one grammar, so the size gap is largely a cost of generality.
- The experiment covers one model, one prompt and one response per item. A larger model,
  or a prompt containing the rules, might do better.
- The rules define the expected answers, so their full coverage is not a test score.
- Rule counts by type and average rule lengths are approximations.

## Contents

| Path | What it is |
|---|---|
| `panini_sanskrit.pdf`, `panini_sanskrit.tex` | The paper and its LaTeX source |
| `verify_numbers.py` | Recomputes the derived numbers and checks them against the paper |
| `experiment/prompt.txt` | The prompt sent to the model |
| `experiment/sandhi_results_raw.csv` | All 153 pairs: inputs, expected form, model output, sūtra, tokens |
| `experiment/sandhi_summary.csv` | Summary of the run |
| `experiment/score_results.py` | Recomputes the accuracy tables from the raw log |

## Checking the numbers

Python 3, no extra packages:

```
python3 verify_numbers.py
python3 experiment/score_results.py
```

To rebuild the PDF: `latexmk -pdf panini_sanskrit.tex`

## References

The full list is in the paper. Main sources: Briggs (1985), Ingerman (1967), Katre (1987),
Kiparsky (2009), Petersen (2004), Staal (1965), Shannon (1948), Vaswani et al. (2017),
Patterson et al. (2021), Li et al. (2023).
