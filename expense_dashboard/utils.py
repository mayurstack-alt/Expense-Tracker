"""
utils.py - Data Handling Functions
Responsibilities: Load, save, and add expense records to/from data.csv
"""

import pandas as pd
import os

# ──────────────────────────────────────────────
# Constants
# ──────────────────────────────────────────────
DATA_FILE = os.path.join(os.path.dirname(__file__), "data.csv")
COLUMNS = ["Date", "Category", "Amount", "Note"]


# ──────────────────────────────────────────────
# Load Data
# ──────────────────────────────────────────────
def load_data() -> pd.DataFrame:
    """
    Load expense data from CSV file.
    If the file doesn't exist, create an empty one with the correct columns.

    Returns:
        pd.DataFrame: DataFrame containing all expenses.
    """
    if not os.path.exists(DATA_FILE):
        # Create an empty CSV with headers if it doesn't exist
        df = pd.DataFrame(columns=COLUMNS)
        df.to_csv(DATA_FILE, index=False)
        return df

    try:
        df = pd.read_csv(DATA_FILE)

        # Ensure required columns exist (handle partial files)
        for col in COLUMNS:
            if col not in df.columns:
                df[col] = "" if col == "Note" else None

        # Parse dates safely
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
        df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce").fillna(0.0)
        df.dropna(subset=["Date"], inplace=True)

        return df.reset_index(drop=True)

    except Exception as e:
        print(f"[Error] Could not load data: {e}")
        return pd.DataFrame(columns=COLUMNS)


# ──────────────────────────────────────────────
# Save Data
# ──────────────────────────────────────────────
def save_data(df: pd.DataFrame) -> bool:
    """
    Save the given DataFrame to the CSV file.

    Args:
        df (pd.DataFrame): DataFrame to save.

    Returns:
        bool: True if successful, False otherwise.
    """
    try:
        # Format date back to string before saving
        df_to_save = df.copy()
        df_to_save["Date"] = df_to_save["Date"].dt.strftime("%Y-%m-%d")
        df_to_save.to_csv(DATA_FILE, index=False)
        return True
    except Exception as e:
        print(f"[Error] Could not save data: {e}")
        return False


# ──────────────────────────────────────────────
# Add Expense
# ──────────────────────────────────────────────
def add_expense(date, category: str, amount: float, note: str = "") -> pd.DataFrame:
    """
    Add a new expense entry to the dataset and save it.

    Args:
        date: Date of the expense (datetime.date or str).
        category (str): Expense category (e.g., Food, Rent).
        amount (float): Expense amount in currency units.
        note (str): Optional note/description.

    Returns:
        pd.DataFrame: Updated DataFrame with the new entry appended.
    """
    df = load_data()

    new_row = pd.DataFrame(
        [
            {
                "Date": pd.to_datetime(date),
                "Category": category.strip(),
                "Amount": round(float(amount), 2),
                "Note": note.strip(),
            }
        ]
    )

    df = pd.concat([df, new_row], ignore_index=True)
    save_data(df)
    return df
