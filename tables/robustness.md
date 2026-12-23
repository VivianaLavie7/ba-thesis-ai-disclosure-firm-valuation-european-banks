**Robustness tests: price-to-book ratio on AI disclosure (FY2025)**

| Specification                               | AI variable                         |   Coefficient |    SE |   p-value | 95 % CI         | ROE      |   N |   Adj. R² |
|:--------------------------------------------|:------------------------------------|--------------:|------:|----------:|:----------------|:---------|----:|----------:|
| Base model (1)                              | AI Disclosure Index (AIDI)          |        -0.04  | 0.059 |     0.499 | [-0.155, 0.076] | 0.107**  |  85 |      0.44 |
| Without Shawbrook / Banca Sella (P/B check) | AI Disclosure Index (AIDI)          |        -0.013 | 0.066 |     0.845 | [-0.142, 0.116] | 0.106**  |  83 |      0.47 |
| Without narrative-only reports              | AI Disclosure Index (AIDI)          |        -0.009 | 0.052 |     0.858 | [-0.111, 0.092] | 0.112**  |  82 |      0.51 |
| Without manually entered banks              | AI Disclosure Index (AIDI)          |        -0.039 | 0.062 |     0.53  | [-0.161, 0.083] | 0.107**  |  82 |      0.45 |
| Without listed subsidiaries                 | AI Disclosure Index (AIDI)          |        -0.03  | 0.051 |     0.559 | [-0.129, 0.070] | 0.104**  |  74 |      0.45 |
| Euro area banks only                        | AI Disclosure Index (AIDI)          |         0.074 | 0.149 |     0.62  | [-0.218, 0.366] | 0.118    |  40 |      0.48 |
| Without British banks                       | AI Disclosure Index (AIDI)          |        -0.002 | 0.096 |     0.98  | [-0.190, 0.185] | 0.123**  |  75 |      0.44 |
| ln(1+AIDI)                                  | ln(1+AIDI)                          |        -0.162 | 0.221 |     0.462 | [-0.595, 0.271] | 0.108**  |  85 |      0.45 |
| Winsorised 1/99 % (P/B, AIDI)               | AIDI (winsorised)                   |        -0.049 | 0.058 |     0.398 | [-0.164, 0.065] | 0.093*** |  85 |      0.5  |
| + ln(words) (report length)                 | AI Disclosure Index (AIDI)          |        -0.042 | 0.064 |     0.512 | [-0.167, 0.083] | 0.108**  |  85 |      0.44 |
| ln(1+hits) + ln(words) (raw count)          | ln(1+hits)                          |        -0.058 | 0.145 |     0.69  | [-0.342, 0.226] | 0.106**  |  85 |      0.44 |
| Region FE instead of country FE             | AI Disclosure Index (AIDI)          |        -0.054 | 0.033 |     0.1   | [-0.118, 0.010] | 0.102*** |  91 |      0.44 |
| AIDI case-insensitive ("AI" any case)       | AIDI (case-insensitive)             |        -0.033 | 0.061 |     0.587 | [-0.152, 0.086] | 0.106**  |  85 |      0.44 |
| Dependent variable own P/B                  | AI Disclosure Index (AIDI)          |        -0.023 | 0.055 |     0.672 | [-0.132, 0.085] | 0.112**  |  85 |      0.44 |
| Gov/Risk dummy (any hit)                    | Sub-index: AI opportunities / usage |        -0.063 | 0.085 |     0.461 | [-0.229, 0.104] | 0.108**  |  85 |      0.44 |
| Gov/Risk dummy (any hit)                    | Gov/Risk dummy                      |         0.03  | 0.237 |     0.9   | [-0.435, 0.494] | 0.108**  |  85 |      0.44 |

*Notes:* Each row reports one OLS regression. Controls: ROE, CET1 ratio, cost-income ratio, ln(total assets); country fixed effects unless stated otherwise; HC3 standard errors. Narrative-only reports: annual reports without financial statements. Own P/B: market capitalisation at 30 June 2026 divided by total common equity FY2025. Variance inflation factors (base model without fixed effects): AI Disclosure Index 1.26, Return on equity 2.11, CET1 ratio 1.19, Cost-income ratio 2.06, ln(total assets) 1.31. * p < 0.1, ** p < 0.05, *** p < 0.01.
