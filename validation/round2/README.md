# Validation round 2: the narrowed context rule

`draw_sample.py` draws 50 hits (seed 20261222), shuffled; 49 of them were not used in round 1:
- 20 of the 114 hits removed when the context rule was narrowed from the sentence to the clause (14 R08, 4 V05, 2 C12): were they rightly removed? One of them (BMPSIM, p. 44) had already been coded in round 1, because this part does not exclude round 1.
- 30 hits of the final index (10 R08, 5 V05, 15 from all other terms): precision of the final index.

`hits_sentence_rule.csv` is the index with the original sentence rule (4,804 hits); the removed hits are its difference to `results/hits.csv`.

1. The author codes `coding.xlsx` without looking at `key.csv` (it shows the parts).
2. `python validation/evaluate.py` writes `results_round2.md`.
3. Decision rule set before coding: if the precision of the R08 hits of the final index is below 70 %, the index is also reported without R08.
