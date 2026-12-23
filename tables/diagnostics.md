**Exploratory diagnostics: AIDI coefficient**

| Specification                                      |   Coefficient |    SE |   p-value | 95 % CI         |   N |
|:---------------------------------------------------|--------------:|------:|----------:|:----------------|----:|
| Base model (1)                                     |        -0.045 | 0.058 |     0.438 | [-0.158, 0.068] |  85 |
| Without 13 influential banks (Cook's D > 4/N)      |        -0.019 | 0.044 |     0.671 | [-0.105, 0.068] |  71 |
| Dependent variable ln(P/B)                         |        -0.062 | 0.04  |     0.122 | [-0.140, 0.017] |  85 |
| Without Banca Transilvania (narrative-only report) |        -0.019 | 0.051 |     0.705 | [-0.119, 0.080] |  83 |
| ROE computed as net income / common equity         |        -0.045 | 0.057 |     0.423 | [-0.156, 0.065] |  85 |
| Base model, banks with fee data                    |        -0.049 | 0.077 |     0.526 | [-0.201, 0.103] |  73 |
| + fee and commission income share (planned test)   |        -0.049 | 0.081 |     0.544 | [-0.208, 0.110] |  73 |

*Notes:* OLS with country fixed effects (singletons removed), HC3 standard errors.
