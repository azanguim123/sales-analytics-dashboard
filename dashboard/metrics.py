"""Data loading and KPI calculations, kept free of Streamlit so they can be tested."""
from pathlib import Path

import pandas as pd

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "cleaned_superstore.csv"

# CSV column -> label used in the dashboard
COLUMNS = {
    "order_id": "Order ID",
    "order_date": "Order Date",
    "ship_date": "Ship Date",
    "customer_id": "Customer ID",
    "segment": "Segment",
    "region": "Region",
    "category": "Category",
    "sub_category": "Sub-Category",
    "product_name": "Product Name",
    "sales": "Sales",
    "profit": "Profit",
}


def load_data(path: Path = DATA_PATH) -> pd.DataFrame:
    df = pd.read_csv(path, usecols=list(COLUMNS), parse_dates=["order_date", "ship_date"])
    return df.rename(columns=COLUMNS)


def kpis(df: pd.DataFrame) -> dict:
    sales = df["Sales"].sum()
    orders = df["Order ID"].nunique()
    profit = df["Profit"].sum()
    return {
        "sales": sales,
        "orders": orders,
        "customers": df["Customer ID"].nunique(),
        "avg_order_value": sales / orders if orders else 0.0,
        "avg_days_to_ship": (df["Ship Date"] - df["Order Date"]).dt.days.mean(),
        "profit": profit,
        "margin_pct": 100 * profit / sales if sales else 0.0,
    }


def monthly_sales(df: pd.DataFrame) -> pd.Series:
    return df.resample("MS", on="Order Date")["Sales"].sum().rename("Sales")


def top(df: pd.DataFrame, by: str, n: int = 10, value: str = "Sales") -> pd.Series:
    return df.groupby(by)[value].sum().sort_values(ascending=False).head(n)
