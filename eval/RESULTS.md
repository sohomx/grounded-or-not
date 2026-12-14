# Evaluation results

Set: `eval/cases.json` — 30 claim-level cases over 4 short reference
documents (a product policy page, an aquatic centre page, a SaaS pricing
page, a course description). Expected mix: 11 supported, 10 not_supported,
9 in_between. Labels were written from the documents first, as what a
careful human would say, and the checker was run afterwards
(`python3 eval/run_eval.py`). No checker logic or thresholds were changed
for this run; this is measurement only.

## Headline numbers

- **Overall accuracy: 22/30 = 73%**
- Accuracy by expected verdict:
  - supported: **6/11 = 55%**
  - not_supported: **8/10 = 80%**
  - in_between: **8/9 = 89%**

Confusion breakdown (expected → got):

| expected | → supported | → not_supported | → in_between |
|---|---|---|---|
| supported (11) | 6 | 0 | 5 |
| not_supported (10) | 2 | 8 | 0 |
| in_between (9) | 1 | 0 | 8 |

## Where it fails, honestly

**Paraphrase is the big one, as the README already admits.** All five
supported misses are the same error: a claim that faithfully restates the
reference in different words scores below the 75% coverage line and lands
on in_between. The three deliberate paraphrases (A3, B3, C7) all fail this
way, and so does one light reword (C2: "get 30 percent off" against
"receive a 30 percent discount"). The fifth, A8, is the related
single-sentence limit: the claim combines two reference sentences, each
fully stated, but no single sentence covers enough of it. The direction
of the error is the intended one — the checker downgrades rather than
certifies — but 55% on supported claims is the weakest part of the
system, and this set puts a number on it.

**Two not_supported claims were certified as supported, and those are
the worse errors.** B6 flips meaning with an antonym instead of a
negation word ("open on public holidays" against "closed on public
holidays"); the negation check only looks for words like "not" and
"never", so it never fires, and word coverage does the rest. D4 swaps a
non-numeric detail ("15 April" against "15 March"); the number check
only catches digits, so a changed month name is invisible to it. Both
cases pass at exactly the 75% coverage line.

**One in_between claim was certified as supported.** C6 attaches the Pro
plan's "unlimited invoices" to the Basic plan. The checker matched the
claim against the Pro sentence, which covers most of its words, because
coverage counts words, not which entity they belong to. The checker has
no notion of attribution, and this case shows it.

**What holds up.** Invented facts (A4, B4, C3, D2), explicit negation
flips (A5, B5, C4, D3), and digit changes (A6, B7, C5, D5) are all caught.
Every in_between case built from a stated half plus an invented half
(A7, B8, D6, D7) is caught too. Nothing true was ever called
not_supported, and nothing invented was called in_between: the errors
sit at the supported boundary, in both directions.

## Labelling note

After the run, every failing label was re-read against its document. No
label was changed: all eight failures are checker errors, not labelling
errors. The closest call is C6, kept at in_between because half the claim
is stated of Basic and half is added to it (the feature is stated in the
document, but of a different plan), which matches the "part stated, part
added" definition used throughout the set.
