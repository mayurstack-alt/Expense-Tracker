"""
analysis.py - Data Analysis Logic Layer
Responsibilities: Compute totals, groupings, trends, and filtered views
"""

import pandas as pd
from typing import Tuple


# ──────────────────────────────────────────────
# Total Expense
# ──────────────────────────────────────────────
def get_total_expense(df: pd.DataFrame) -> float:
    """
    Calculate the total sum of all expenses.

    Args:
        df (pd.DataFrame): Expense data.

    Returns:
        float: Sum of all amounts.
    """
    if df.empty:
        return 0.0
    return round(df["Amount"].sum(), 2)


# ──────────────────────────────────────────────
# Category-wise Expense
# ──────────────────────────────────────────────
def get_category_expense(df: pd.DataFrame) -> pd.Series:
    """
    Group expenses by category and compute totals.

    Args:
        df (pd.DataFrame): Expense data.

    Returns:
        pd.Series: Total amount per category, sorted descending.
    """
    if df.empty:
        return pd.Series(dtype=float)
    return df.groupby("Category")["Amount"].sum().sort_values(ascending=False)


# ──────────────────────────────────────────────
# Monthly Expense Trend
# ──────────────────────────────────────────────
def get_monthly_expense(df: pd.DataFrame) -> pd.Series:
    """
    Group expenses by month and compute monthly totals.

    Args:
        df (pd.DataFrame): Expense data.

    Returns:
        pd.Series: Total amount per month (index as 'YYYY-MM').
    """
    if df.empty:
        return pd.Series(dtype=float)

    df = df.copy()
    df["Month"] = df["Date"].dt.to_period("M").astype(str)
    monthly = df.groupby("Month")["Amount"].sum().sort_index()
    return monthly


# ──────────────────────────────────────────────
# Top Spending Category
# ──────────────────────────────────────────────
def get_top_category(df: pd.DataFrame) -> Tuple[str, float]:
    """
    Identify the category with the highest total spending.

    Args:
        df (pd.DataFrame): Expense data.

    Returns:
        Tuple[str, float]: (category name, total amount)
    """
    if df.empty:
        return ("N/A", 0.0)
    cat = get_category_expense(df)
    return (cat.idxmax(), round(cat.max(), 2))


# ──────────────────────────────────────────────
# Filtered Data by Date Range
# ──────────────────────────────────────────────
def get_filtered_data(
    df: pd.DataFrame, start_date, end_date
) -> pd.DataFrame:
    """
    Filter expense records between start_date and end_date (inclusive).

    Args:
        df (pd.DataFrame): Full expense DataFrame.
        start_date: Start of the date range.
        end_date: End of the date range.

    Returns:
        pd.DataFrame: Filtered DataFrame.
    """
    if df.empty:
        return df

    start = pd.to_datetime(start_date)
    end = pd.to_datetime(end_date)

    mask = (df["Date"] >= start) & (df["Date"] <= end)
    return df[mask].reset_index(drop=True)


# ──────────────────────────────────────────────
# Highest Single Expense
# ──────────────────────────────────────────────
def get_highest_expense(df: pd.DataFrame) -> float:
    """
    Find the single largest expense amount.

    Args:
        df (pd.DataFrame): Expense data.

    Returns:
        float: Maximum expense.
    """
    if df.empty:
        return 0.0
    return round(df["Amount"].max(), 2)


# ──────────────────────────────────────────────
# Average Expense
# ──────────────────────────────────────────────
def get_average_expense(df: pd.DataFrame) -> float:
    """
    Compute the average expense amount.

    Args:
        df (pd.DataFrame): Expense data.

    Returns:
        float: Mean of all expenses.
    """
    if df.empty:
        return 0.0
    return round(df["Amount"].mean(), 2)
