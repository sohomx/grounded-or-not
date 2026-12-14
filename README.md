# Grounded or not

A small checker that takes a **reference document** and an **AI-generated answer**
and returns a **per-claim verdict**: is each claim in the answer actually supported
by the reference?

Built as the take-home for the SafeAI Global Generative AI Engineer application.
Build agent: Muse (Muse Wonder), cleared with the hiring team in writing
(Diby, frty2.ai, Dec 11, 2026: "You may use Muse too, or any agent for that matter").

## Verdicts

Every claim in the answer gets exactly one of:

- `supported` — the reference states it
- `not_supported` — the reference contradicts it, or it appears nowhere in the reference
- `in_between` — the reference partially covers it (part stated, part added),
  or covers it with a detail changed, such as a number the reference never gives

## How it works

Deterministic, no model call, no dependencies. Three steps per claim:

1. **Split.** The answer is split into claims, one per sentence or list item.
   Connective tissue ("In summary,") is stripped, not judged.
2. **Evidence first.** The reference is split into sentences, and each claim is
   matched to the single reference sentence covering the most of the claim's
   content words (stopwords removed, crude suffix stemming, so word order and
   "ships"/"shipping" do not matter). That sentence is returned as the evidence
   quote, so a reviewer can check the verdict without trusting the score.
3. **Judge.** The verdict comes from three checks on that pair: content-word
   coverage (supported at 75% or more, in-between from 40%), a number check
   (a number in the claim that appears nowhere in the reference downgrades to
   in-between), and a negation check (a high-coverage match that flips negation
   is not_supported: the reference says the opposite).

Every verdict carries the claim, the evidence quote (or why there is none), and
one plain sentence saying why.

## Evaluation

`eval/` holds a small labelled set: 30 single-claim cases over four short
reference documents (a product policy page, an aquatic centre page, a SaaS
pricing page, a course description), labelled with the verdict a careful
human would give — 11 supported, 10 not_supported, 9 in_between. It covers
exact and reworded support, invented facts, negation flips, changed
numbers, half-invented claims, faithful paraphrases, and one claim that
needs two reference sentences combined. Run it with
`python3 eval/run_eval.py`; the full results and error analysis are in
`eval/RESULTS.md`.

Headline result: **73% overall (22/30)** — 55% on supported claims, 80% on
not_supported, 89% on in_between. The coverage thresholds above (75% and
40%) are untuned defaults, chosen by judgement; this set is what now
measures them, and it shows where they cost: faithful paraphrases
downgrade to in_between, while an antonym flip and a swapped month name
slip through as supported.

## Limits, stated plainly

- **Paraphrase sensitivity.** A synonym the reference never uses ("cost" where
  the reference says "price") counts as uncovered, so a faithful paraphrase can
  land on in_between. The bias is deliberate: when unsure, this checker
  downgrades rather than certifies. A model-based judge would paraphrase better
  and be harder to audit; that trade is the main thing more time would revisit,
  ideally as a hybrid where the deterministic pass handles numbers and negation
  and a model only adjudicates the in-between band.
- **One claim per sentence.** A sentence carrying two assertions is judged as
  one claim; if half is invented, the verdict is in_between rather than a split.
- **Single-sentence evidence.** A claim supported only by combining two
  reference sentences will score partial coverage.
- **No inference.** "Children under 12 enter free" does not support "a family
  with a 10-year-old pays only for the adults", even though it follows. The
  checker verifies statement, not entailment.

## Run

```bash
python -m grounded examples/case-03-mixed          # human-readable verdicts
python -m grounded examples/case-03-mixed --json   # machine-readable
python -m grounded reference.txt answer.txt        # your own pair
python -m pytest tests/ -q                         # 8 tests
```

Example output (`case-03-mixed`):

```
[supported] The city pool opens for the summer season on 1 June.
    evidence: The city pool opens for the summer season on 1 June.
[not_supported] The pool has an Olympic diving platform and a heated indoor section.
    why: No passage in the reference covers this claim (best match covers 14% of its content words).
[in_between] Adult entry costs 5 dollars, and a season pass gives unlimited entry all summer.
    evidence: Adult entry costs 5 dollars and children under 12 enter free.
    why: The reference covers part of this claim (45% of its content words); the rest is added.
```

## Layout

```
grounded/     the checker package (claims, checker, verdicts, CLI)
examples/     three self-written cases: supported / not supported / mixed
tests/        tests against the examples plus edge cases
eval/         labelled set of 30 claim-level cases, runner, and results
```

## Examples

- `examples/case-01-supported/` — every claim in the answer is in the reference
- `examples/case-02-not-supported/` — invented warranty and review claims
- `examples/case-03-mixed/` — one supported, one invented, one partial claim

Each case folder holds `reference.txt` and `answer.txt`, both written for
this exercise.
