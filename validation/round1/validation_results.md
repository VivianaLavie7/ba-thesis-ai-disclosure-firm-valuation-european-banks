# Validation round 1: precision of the index (December 2026)

Each hit was read in the original report by the author. Sample: 50 random hits (seed 2026), stratified: 20 AI Core, 10 each Generative AI, AI Governance, AI Risk / Regulation. File: `validation_hits_v2.xlsx`.

## 1 Is the hit about AI? (precision)

| Category | Hits checked | About AI | Precision | Hits in full index (old rule) |
|---|---|---|---|---|
| AI Core | 20 | 20 | 100 % | 3,464 |
| Generative AI | 10 | 10 | 100 % | 530 |
| AI Governance | 10 | 9 | 90 % | 271 |
| AI Risk / Regulation | 10 | 5 | 50 % | 539 |
| **Total (sample)** | 50 | 44 | **88 %** | 4,804 |
| **Weighted by category size** | | | **≈ 94 %** | |

All 6 false positives are context terms (ⓒ): cybersecurity (3), discrimination, accountability, creditworthiness. Cause: the context rule ("AI" in the same sentence) treated bullet lists, colon-introduced lists and very long boilerplate sentences (forward-looking statements) as one sentence. Of 8 context-term hits in the sample, only 2 were correct (DBK "bias", DBK "data protection").

## 2 Is the category right? (only the 44 AI hits)

| Assigned category | AI hits | Right category | Share | Should be |
|---|---|---|---|---|
| AI Core | 20 | 12 | 60 % | 7 × Governance, 1 × Risk/Reg |
| Generative AI | 10 | 6 | 60 % | 3 × Risk/Reg, 1 × Governance |
| AI Governance | 9 | 7 | 78 % | 2 × Risk/Reg |
| AI Risk / Regulation | 5 | 4 | 80 % | 1 × Governance |
| **Total** | 44 | 29 | **66 %** | |

Direction: statements about board/committee oversight, AI principles, training (Governance) and about AI as a source of risk (fraud, deepfakes, financial crime) and external regulation (Risk/Reg) often contain only "AI" or a GenAI term and are therefore counted in AI Core or Generative AI. The category split understates Governance and Risk/Regulation and overstates AI Core / Generative AI. The total AIDI is not affected.

## 3 Consequence

The context rule was narrowed to the clause around the term (boundaries: sentence end, semicolon, colon, bullet characters, "(i)" numbering; at most 250 characters on each side). On the six affected banks this removes 4 of the 6 false positives and keeps both correct context hits. All results in this repository use the narrowed rule.
