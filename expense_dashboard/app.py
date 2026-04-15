"""
app.py - Smart Expense Tracker Dashboard
Main Streamlit application integrating all modules:
    utils.py    → data loading/saving/adding
    analysis.py → statistical computations
    charts.py   → matplotlib visualizations
"""

import streamlit as st
import pandas as pd
from datetime import date, timedelta

# ── Local module imports ──────────────────────────────────────────────────────
from utils import load_data, add_expense
from analysis import (
    get_total_expense,
    get_category_expense,
    get_monthly_expense,
    get_top_category,
    get_filtered_data,
    get_highest_expense,
    get_average_expense,
)
from charts import plot_bar_chart, plot_pie_chart, plot_line_chart

# ─────────────────────────────────────────────────────────────────────────────
# PAGE CONFIGURATION
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="💰 Expense Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────────────────
# CUSTOM CSS — Dark premium theme
# ─────────────────────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    /* ── Google Font ── */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* ── Global Background ── */
    .stApp {
        background: linear-gradient(135deg, #0F172A 0%, #1E1B4B 100%);
        color: #E2E8F0;
    }

    /* ── Sidebar ── */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1E1B4B 0%, #0F172A 100%);
        border-right: 1px solid #312E81;
    }
    [data-testid="stSidebar"] .stButton > button {
        background: linear-gradient(135deg, #7C3AED, #4F46E5);
        color: white;
        border: none;
        border-radius: 10px;
        font-weight: 600;
        width: 100%;
        padding: 0.6rem 1rem;
        transition: all 0.3s ease;
        font-size: 15px;
    }
    [data-testid="stSidebar"] .stButton > button:hover {
        background: linear-gradient(135deg, #6D28D9, #4338CA);
        transform: translateY(-1px);
        box-shadow: 0 4px 15px rgba(124, 58, 237, 0.4);
    }

    /* ── Metric Cards ── */
    [data-testid="stMetricValue"] {
        font-size: 1.8rem !important;
        font-weight: 700 !important;
        color: #A78BFA !important;
    }
    [data-testid="stMetricLabel"] {
        font-size: 0.85rem !important;
        color: #94A3B8 !important;
        font-weight: 500 !important;
    }
    [data-testid="metric-container"] {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(124, 58, 237, 0.25);
        border-radius: 14px;
        padding: 1rem 1.2rem;
        backdrop-filter: blur(8px);
    }

    /* ── Section Headers ── */
    h1 { color: #EDE9FE !important; font-weight: 700 !important; }
    h2 { color: #C4B5FD !important; font-weight: 600 !important; }
    h3 { color: #A78BFA !important; font-weight: 600 !important; }

    /* ── DataFrames ── */
    [data-testid="stDataFrame"] {
        border-radius: 12px;
        overflow: hidden;
        border: 1px solid rgba(124, 58, 237, 0.2);
    }

    /* ── Divider ── */
    hr { border-color: #312E81 !important; }

    /* ── Warning / Info banners ── */
    .warning-box {
        background: linear-gradient(135deg, rgba(239,68,68,0.15), rgba(220,38,38,0.08));
        border: 1px solid rgba(239, 68, 68, 0.5);
        border-left: 4px solid #EF4444;
        border-radius: 10px;
        padding: 14px 18px;
        margin: 10px 0;
        color: #FCA5A5;
        font-weight: 500;
    }
    .info-box {
        background: linear-gradient(135deg, rgba(16,185,129,0.15), rgba(5,150,105,0.08));
        border: 1px solid rgba(16, 185, 129, 0.4);
        border-left: 4px solid #10B981;
        border-radius: 10px;
        padding: 14px 18px;
        margin: 10px 0;
        color: #6EE7B7;
        font-weight: 500;
    }
    .section-card {
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(124, 58, 237, 0.18);
        border-radius: 16px;
        padding: 1.2rem 1.5rem;
        margin-bottom: 1.2rem;
        backdrop-filter: blur(6px);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ─────────────────────────────────────────────────────────────────────────────
# CONSTANTS
# ─────────────────────────────────────────────────────────────────────────────
CATEGORIES = [
    "Food", "Transport", "Shopping", "Health",
    "Utilities", "Entertainment", "Education", "Rent", "Other"
]

DEFAULT_BUDGET = 10_000.0   # ₹ monthly budget cap for warning system


# ─────────────────────────────────────────────────────────────────────────────
# SESSION STATE — persist budget setting across reruns
# ─────────────────────────────────────────────────────────────────────────────
if "monthly_budget" not in st.session_state:
    st.session_state.monthly_budget = DEFAULT_BUDGET
if "success_msg" not in st.session_state:
    st.session_state.success_msg = ""


# ─────────────────────────────────────────────────────────────────────────────
# SIDEBAR — Add Expense + Settings
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 💰 Expense Tracker")
    st.markdown("---")

    # ── Add Expense Form ──────────────────────────────────────────────────
    st.markdown("### ➕ Add New Expense")

    with st.form(key="add_expense_form", clear_on_submit=True):
        exp_date = st.date_input("📅 Date", value=date.today())
        exp_category = st.selectbox("🏷️ Category", CATEGORIES)
        exp_amount = st.number_input(
            "💵 Amount (₹)", min_value=0.01, step=10.0, format="%.2f"
        )
        exp_note = st.text_input("📝 Note (optional)", placeholder="e.g. Grocery run")
        submitted = st.form_submit_button("✅ Add Expense")

    if submitted:
        if exp_amount <= 0:
            st.error("⚠️ Amount must be greater than ₹0.")
        else:
            add_expense(exp_date, exp_category, exp_amount, exp_note)
            st.session_state.success_msg = (
                f"✅ Added ₹{exp_amount:,.2f} under **{exp_category}**!"
            )
            st.rerun()

    # Show success message after rerun
    if st.session_state.success_msg:
        st.success(st.session_state.success_msg)
        st.session_state.success_msg = ""

    st.markdown("---")

    # ── Budget Settings ───────────────────────────────────────────────────
    st.markdown("### ⚙️ Budget Settings")
    new_budget = st.number_input(
        "Monthly Budget (₹)",
        min_value=500.0,
        step=500.0,
        value=st.session_state.monthly_budget,
        format="%.2f",
        key="budget_input",
    )
    st.session_state.monthly_budget = new_budget

    st.markdown("---")

    # ── Date Filter ───────────────────────────────────────────────────────
    st.markdown("### 📆 Filter by Date Range")
    filter_start = st.date_input(
        "From", value=date.today() - timedelta(days=90), key="filter_start"
    )
    filter_end = st.date_input("To", value=date.today(), key="filter_end")

    if filter_start > filter_end:
        st.error("⚠️ Start date must be before end date.")

    st.markdown("---")
    st.markdown(
        "<p style='color:#475569; font-size:12px; text-align:center;'>"
        "Built with ❤️ using Streamlit</p>",
        unsafe_allow_html=True,
    )


# ─────────────────────────────────────────────────────────────────────────────
# LOAD DATA
# ─────────────────────────────────────────────────────────────────────────────
df_all = load_data()
df = get_filtered_data(df_all, filter_start, filter_end)


# ─────────────────────────────────────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────────────────────────────────────
st.markdown(
    "<h1 style='text-align:center; padding: 0.2rem 0 0.5rem;'>"
    "📊 Smart Expense Tracker</h1>",
    unsafe_allow_html=True,
)
st.markdown(
    "<p style='text-align:center; color:#94A3B8; margin-bottom:1.5rem;'>"
    "Track, analyze, and control your spending — all in one place.</p>",
    unsafe_allow_html=True,
)


# ─────────────────────────────────────────────────────────────────────────────
# BUDGET WARNING SYSTEM
# ─────────────────────────────────────────────────────────────────────────────
def _budget_check(df_filtered: pd.DataFrame, budget: float) -> None:
    """Check current month's spend against the user-defined budget."""
    today = date.today()
    current_month = f"{today.year}-{today.month:02d}"

    df_month = df_filtered.copy()
    if df_month.empty:
        return

    df_month["Month"] = df_month["Date"].dt.to_period("M").astype(str)
    this_month_df = df_month[df_month["Month"] == current_month]
    this_month_total = this_month_df["Amount"].sum() if not this_month_df.empty else 0.0
    pct = (this_month_total / budget) * 100 if budget > 0 else 0

    if pct >= 100:
        st.markdown(
            f"<div class='warning-box'>🚨 <strong>Budget Exceeded!</strong> "
            f"You've spent ₹{this_month_total:,.2f} this month — "
            f"<strong>{pct:.1f}%</strong> of your ₹{budget:,.2f} budget.</div>",
            unsafe_allow_html=True,
        )
    elif pct >= 80:
        st.markdown(
            f"<div class='warning-box'>⚠️ <strong>Budget Alert!</strong> "
            f"You've used <strong>{pct:.1f}%</strong> (₹{this_month_total:,.2f}) "
            f"of your ₹{budget:,.2f} monthly budget.</div>",
            unsafe_allow_html=True,
        )
    else:
        remaining = budget - this_month_total
        st.markdown(
            f"<div class='info-box'>✅ <strong>Budget On Track</strong> — "
            f"₹{this_month_total:,.2f} spent this month. "
            f"₹{remaining:,.2f} remaining of ₹{budget:,.2f}.</div>",
            unsafe_allow_html=True,
        )


_budget_check(df_all, st.session_state.monthly_budget)
st.markdown("---")


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 1 — KEY METRICS
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("## 📌 Key Metrics")

total   = get_total_expense(df)
highest = get_highest_expense(df)
average = get_average_expense(df)
top_cat, top_amt = get_top_category(df)
count   = len(df)

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("💰 Total Spent",    f"₹{total:,.2f}")
col2.metric("🔺 Highest Expense", f"₹{highest:,.2f}")
col3.metric("📊 Average Expense", f"₹{average:,.2f}")
col4.metric("🏆 Top Category",   top_cat, f"₹{top_amt:,.2f}")
col5.metric("🧾 Transactions",   count)

st.markdown("---")


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 2 — RECENT TRANSACTIONS
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("## 🕒 Recent Transactions")

if df.empty:
    st.info("📭 No transactions found in the selected date range.")
else:
    recent = (
        df.sort_values("Date", ascending=False)
        .head(8)
        .copy()
    )
    recent["Date"] = recent["Date"].dt.strftime("%d %b %Y")
    recent["Amount"] = recent["Amount"].apply(lambda x: f"₹{x:,.2f}")
    st.dataframe(
        recent[["Date", "Category", "Amount", "Note"]],
        use_container_width=True,
        hide_index=True,
    )

st.markdown("---")


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 3 — CHARTS
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("## 📈 Visual Insights")

category_data  = get_category_expense(df)
monthly_data   = get_monthly_expense(df)

# Row 1: Bar + Pie
chart_col1, chart_col2 = st.columns(2, gap="large")

with chart_col1:
    st.markdown("### 💳 Category Breakdown")
    if category_data.empty:
        st.info("No category data to display.")
    else:
        fig_bar = plot_bar_chart(category_data)
        st.pyplot(fig_bar, use_container_width=True)

with chart_col2:
    st.markdown("### 🥧 Spending Share")
    if category_data.empty:
        st.info("No category data to display.")
    else:
        fig_pie = plot_pie_chart(category_data)
        st.pyplot(fig_pie, use_container_width=True)

st.markdown("<br>", unsafe_allow_html=True)

# Row 2: Line Chart (full width)
st.markdown("### 📅 Monthly Trend")
if monthly_data.empty:
    st.info("Not enough data for a monthly trend chart.")
else:
    fig_line = plot_line_chart(monthly_data)
    st.pyplot(fig_line, use_container_width=True)

st.markdown("---")


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 4 — FULL DATA TABLE
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("## 📋 All Transactions")

if df.empty:
    st.info("📭 No records found. Add your first expense from the sidebar!")
else:
    display_df = df.copy().sort_values("Date", ascending=False)
    display_df["Date"] = display_df["Date"].dt.strftime("%d %b %Y")
    display_df["Amount"] = display_df["Amount"].apply(lambda x: f"₹{x:,.2f}")

    # Category filter pill
    cats_available = ["All"] + sorted(df["Category"].unique().tolist())
    selected_cat = st.selectbox("🔍 Filter by Category", cats_available, key="cat_filter")

    if selected_cat != "All":
        display_df = display_df[display_df["Category"] == selected_cat]

    st.dataframe(
        display_df[["Date", "Category", "Amount", "Note"]],
        use_container_width=True,
        hide_index=True,
        height=min(400, 50 + len(display_df) * 36),
    )
    st.caption(f"Showing {len(display_df)} record(s)")

st.markdown("---")


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 5 — CATEGORY SUMMARY TABLE
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("## 🗂️ Category Summary")

if not category_data.empty:
    summary_df = category_data.reset_index()
    summary_df.columns = ["Category", "Total (₹)"]
    summary_df["% of Total"] = (
        summary_df["Total (₹)"] / summary_df["Total (₹)"].sum() * 100
    ).round(1).astype(str) + "%"
    summary_df["Total (₹)"] = summary_df["Total (₹)"].apply(lambda x: f"₹{x:,.2f}")

    st.dataframe(summary_df, use_container_width=True, hide_index=True)
else:
    st.info("No data to summarize.")

# ─────────────────────────────────────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────────────────────────────────────
st.markdown(
    "<p style='text-align:center; color:#334155; font-size:13px; margin-top:2rem;'>"
    "💰 Smart Expense Tracker · Built with Python & Streamlit</p>",
    unsafe_allow_html=True,
)
