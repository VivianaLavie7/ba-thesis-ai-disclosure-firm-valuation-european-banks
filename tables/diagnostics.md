**Exploratory diagnostics: AIDI coefficient**

| Specification                                      |   Coefficient |    SE |   p-value | 95 % CI         |   N |
|:---------------------------------------------------|--------------:|------:|----------:|:----------------|----:|
| Base model (1)                                     |        -0.04  | 0.059 |     0.499 | [-0.155, 0.076] |  85 |
| Without 13 influential banks (Cook's D > 4/N)      |        -0.013 | 0.046 |     0.783 | [-0.102, 0.077] |  71 |
| Dependent variable ln(P/B)                         |        -0.058 | 0.042 |     0.166 | [-0.139, 0.024] |  85 |
| Without Banca Transilvania (narrative-only report) |        -0.014 | 0.052 |     0.794 | [-0.115, 0.088] |  83 |
| ROE computed as net income / common equity         |        -0.038 | 0.058 |     0.512 | [-0.152, 0.076] |  85 |
| Base model, banks with fee data                    |        -0.042 | 0.077 |     0.586 | [-0.192, 0.108] |  73 |
| + fee and commission income share (planned test)   |        -0.041 | 0.08  |     0.606 | [-0.199, 0.116] |  73 |

*Notes:* OLS with country fixed effects (singletons removed), HC3 standard errors.
