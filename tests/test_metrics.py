import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "dashboard"))
from metrics import COLUMNS, DATA_PATH, kpis, load_data, monthly_sales, top  # noqa: E402


@pytest.fixture
def df():
    return pd.DataFrame({
        "Order ID": ["A", "A", "B"],
        "Order Date": pd.to_datetime(["2017-01-05", "2017-01-05", "2017-02-10"]),
        "Ship Date": pd.to_datetime(["2017-01-09", "2017-01-09", "2017-02-12"]),
        "Customer ID": ["c1", "c1", "c2"],
        "Product Name": ["Chair", "Desk", "Chair"],
        "Sales": [100.0, 300.0, 200.0],
        "Profit": [10.0, -30.0, 20.0],
    })


def test_kpis(df):
    k = kpis(df)
    assert k["sales"] == 600
    assert k["orders"] == 2
    assert k["customers"] == 2
    assert k["avg_order_value"] == 300          # per order, not per line
    assert k["avg_days_to_ship"] == pytest.approx((4 + 4 + 2) / 3)
    assert k["margin_pct"] == pytest.approx(0.0)


def test_monthly_sales(df):
    m = monthly_sales(df)
    assert list(m.values) == [400.0, 200.0]


def test_top(df):
    assert top(df, "Product Name").to_dict() == {"Chair": 300.0, "Desk": 300.0}
    assert len(top(df, "Product Name", n=1)) == 1


def test_real_data_file_loads():
    data = load_data(DATA_PATH)
    assert set(COLUMNS.values()) <= set(data.columns)
    assert len(data) == 9800
    assert data["Order Date"].dt.year.between(2015, 2018).all()
    assert (data["Ship Date"] >= data["Order Date"]).all()
