import pandas as pd
import pytest

from aidi import dataset, models
from aidi.config import DATASET

pytestmark = pytest.mark.skipif(not DATASET.exists(),
                                reason="licensed Bloomberg data not included (see data/README.md)")


@pytest.fixture(scope="module")
def d():
    return dataset.load()


def test_base_model(d):
    r = models.fit(models.BASE, d)
    assert int(r.nobs) == 85
    assert round(r.params.AIDI, 3) == -0.045 and round(r.bse.AIDI, 3) == 0.058
    lo, hi = r.conf_int().loc["AIDI"]
    assert (round(lo, 3), round(hi, 3)) == (-0.158, 0.068)


def test_no_fe_model_with_same_sample(d):
    """Section 5.1: without country FE the coefficient is similar in the 85 banks of model (1)."""
    r = models.no_fe_same_sample(d).iloc[0]
    assert r.n == 85
    assert round(r.coef, 3) == -0.057 and round(r.p, 2) == 0.08


def test_npl_model_sample(d):
    assert int(models.fit(f"pb ~ AIDI + {models.CTRL} + npl_ratio + C(country)", d).nobs) == 70


@pytest.mark.parametrize("formula", [models.BASE, f"pb ~ AIDI + {models.CTRL} + npl_ratio + C(country)"])
def test_no_singleton_countries(d, formula):
    r = models.fit(formula, d)
    assert d.loc[r.model.data.row_labels].groupby("country").size().min() >= 2


def test_singletons_dropped_after_missing_values():
    data = pd.DataFrame({"pb": [1, 2, 3, 5, 4, 6, 8, 7], "AIDI": [0, 1, 2, 3, 1, 5, 4, 2],
                         "x": [1, None, 2, 7, 4, 1, 3, 9], "country": ["A", "A", "B", "B", "B", "C", "C", "C"]})
    r = models.fit("pb ~ AIDI + x + C(country)", data)
    assert set(data.loc[r.model.data.row_labels, "country"]) == {"B", "C"}


def test_base_models_cover_all_specs(d):
    est = models.base_models(d)
    assert list(est.model.unique()) == list(models.BASE_MODELS)


def test_t_interval_note(d):
    """Table 7 note: the AIDI interval of model (1) with t critical values (62 degrees of freedom)."""
    from aidi import tables
    assert tables.t_interval_note(models.base_models(d)).endswith("(62 degrees of freedom) the 95 % interval of the "
                                                                   "AIDI coefficient in model (1) is [-0.160, 0.071].")
