import io

import pandas as pd
import pytest

from aidi import dataset
from aidi.config import BLOOMBERG_DIR, DATASET

pytestmark = pytest.mark.skipif(not DATASET.exists() or not BLOOMBERG_DIR.exists(),
                                reason="licensed Bloomberg data not included (see data/README.md)")


@pytest.fixture(scope="module")
def d():
    return dataset.load()


def test_dataset_rebuilds_identically(d):
    buf = io.StringIO()
    dataset.build().to_csv(buf, index=False)
    buf.seek(0)
    pd.testing.assert_frame_equal(pd.read_csv(buf), d)


def test_sample(d):
    assert len(d) == 91
    assert d.country.nunique() == 24
    assert d.ticker.is_unique and d.bank.is_unique


def test_no_missing_core_variables(d):
    core = ["pb", "AIDI", "roe", "cet1", "cir", "ln_ta", "words", "country"]
    assert d[core].notna().all().all()


def test_manual_entries(d):
    assert set(d.loc[d.manual_entry == 1, "name"]) == {"UBS GROUP AG-REG", "ABN AMRO BANK NV-CVA"}


def test_aidi_is_sum_of_categories(d):
    assert ((d[dataset.CATEGORIES].sum(axis=1) - d.AIDI).abs() < 0.01).all()
