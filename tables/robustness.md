**Robustness tests: price-to-book ratio on AI disclosure (FY2025)**

| Specification                               | AI variable                         | Coefficient   |    SE |   p-value | 95 % CI         | ROE      |   N |   Adj. R² |
|:--------------------------------------------|:------------------------------------|:--------------|------:|----------:|:----------------|:---------|----:|----------:|
| Base model (1)                              | AI Disclosure Index (AIDI)          | -0.045        | 0.058 |     0.438 | [-0.158, 0.068] | 0.107**  |  85 |      0.45 |
| Without Shawbrook / Banca Sella (P/B check) | AI Disclosure Index (AIDI)          | -0.018        | 0.064 |     0.774 | [-0.144, 0.107] | 0.106**  |  83 |      0.47 |
| Without narrative-only reports              | AI Disclosure Index (AIDI)          | -0.015        | 0.051 |     0.763 | [-0.115, 0.084] | 0.112**  |  82 |      0.51 |
| Without manually entered banks              | AI Disclosure Index (AIDI)          | -0.045        | 0.061 |     0.465 | [-0.164, 0.075] | 0.107**  |  82 |      0.45 |
| Without listed subsidiaries                 | AI Disclosure Index (AIDI)          | -0.036        | 0.049 |     0.463 | [-0.132, 0.060] | 0.105**  |  74 |      0.45 |
| Euro area banks only                        | AI Disclosure Index (AIDI)          | 0.074         | 0.149 |     0.622 | [-0.219, 0.366] | 0.118    |  40 |      0.48 |
| Without British banks                       | AI Disclosure Index (AIDI)          | -0.009        | 0.098 |     0.928 | [-0.200, 0.182] | 0.123**  |  75 |      0.44 |
| ln(1+AIDI)                                  | ln(1+AIDI)                          | -0.180        | 0.222 |     0.416 | [-0.615, 0.254] | 0.108**  |  85 |      0.45 |
| Winsorised 1/99 % (P/B, AIDI)               | AIDI (winsorised)                   | -0.054        | 0.056 |     0.335 | [-0.165, 0.056] | 0.093*** |  85 |      0.5  |
| + ln(words) (report length)                 | AI Disclosure Index (AIDI)          | -0.047        | 0.062 |     0.451 | [-0.169, 0.075] | 0.108**  |  85 |      0.44 |
| ln(1+hits) + ln(words) (raw count)          | ln(1+hits)                          | -0.065        | 0.146 |     0.659 | [-0.351, 0.222] | 0.106**  |  85 |      0.44 |
| Region FE instead of country FE             | AI Disclosure Index (AIDI)          | -0.055*       | 0.033 |     0.092 | [-0.119, 0.009] | 0.102*** |  91 |      0.44 |
| AIDI case-insensitive ("AI" any case)       | AIDI (case-insensitive)             | -0.038        | 0.06  |     0.526 | [-0.155, 0.079] | 0.106**  |  85 |      0.44 |
| Dependent variable own P/B                  | AI Disclosure Index (AIDI)          | -0.030        | 0.054 |     0.583 | [-0.135, 0.076] | 0.112**  |  85 |      0.44 |
| Gov/Risk dummy (any hit)                    | Sub-index: AI opportunities / usage | -0.066        | 0.081 |     0.413 | [-0.225, 0.093] | 0.109**  |  85 |      0.44 |
| Gov/Risk dummy (any hit)                    | Gov/Risk dummy                      | 0.030         | 0.231 |     0.896 | [-0.423, 0.484] | 0.109**  |  85 |      0.44 |

*Notes:* Each row reports one OLS regression, except the last two rows, which belong to the same regression. Controls: ROE, CET1 ratio, cost-income ratio, ln(total assets); country fixed effects unless stated otherwise; HC3 standard errors. Narrative-only reports: annual reports without financial statements. Own P/B: market capitalisation at 30 June 2026 divided by total common equity FY2025. Variance inflation factors (base model without fixed effects): AI Disclosure Index 1.28, Return on equity 2.12, CET1 ratio 1.19, Cost-income ratio 2.07, ln(total assets) 1.31. * p < 0.1, ** p < 0.05, *** p < 0.01.
