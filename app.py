import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# --- Streamlit Setup ---
st.set_page_config(page_title="💸 Ultimate Spending Analyzer", layout="wide")
st.title("💸 Ultimate Spending Analyzer")

# --- Dark Modern Theme Styling ---
st.markdown("""
    <style>
        /* Background */
        .stApp {
            background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
            color: #f1f1f1;
            font-family: "Segoe UI", sans-serif;
        }

        /* Sidebar */
        [data-testid="stSidebar"] {
            background: rgba(20, 20, 20, 0.6);
            backdrop-filter: blur(12px);
            border-radius: 16px;
            padding: 20px;
            color: #e0e0e0;
        }

        /* Headers */
        h1 {
            font-size: 40px;
            background: linear-gradient(90deg, #00f2fe, #4facfe);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-weight: 800;
        }
        h2, h3 {
            color: #4facfe;
            font-weight: 600;
            margin-top: 30px;
        }

        /* Metrics */
        div[data-testid="stMetricValue"] {
            font-size: 26px;
            font-weight: bold;
            color: #00f2fe;
        }
        div[data-testid="stMetricLabel"] {
            font-weight: 500;
            color: #ddd;
        }

        /* Buttons */
        button[kind="primary"] {
            background: linear-gradient(90deg, #00f2fe, #4facfe) !important;
            color: white !important;
            border-radius: 12px !important;
            padding: 10px 20px !important;
            font-weight: 600 !important;
            border: none !important;
            transition: 0.3s;
        }
        button[kind="primary"]:hover {
            filter: brightness(1.2);
            box-shadow: 0 0 15px #00f2fe;
        }

        /* DataFrames / Tables */
        .stDataFrame, .stTable {
            border: none;
            border-radius: 12px;
            background: rgba(255,255,255,0.05);
            color: #f1f1f1;
            box-shadow: 0 4px 12px rgba(0,0,0,0.4);
            overflow: hidden;
        }

        /* Download button */
        .stDownloadButton button {
            background: linear-gradient(90deg, #4facfe, #00f2fe) !important;
            color: white !important;
            border-radius: 10px !important;
            font-weight: 600;
            border: none !important;
            transition: 0.3s;
        }
        .stDownloadButton button:hover {
            filter: brightness(1.2);
            box-shadow: 0 0 15px #4facfe;
        }
    </style>
""", unsafe_allow_html=True)

# --- File Upload ---
uploaded_file = st.file_uploader("📂 Upload your bank transactions (CSV)", type=["csv"])

# --- Category Keywords Map ---
category_keywords = {
    'Food': ['zomato', 'swiggy', 'domino', 'restaurant'],
    'Shopping': ['amazon', 'flipkart', 'myntra'],
    'Travel': ['uber', 'ola', 'irctc', 'flight'],
    'Groceries': ['dmart', 'bazaar', 'grocery'],
    'Entertainment': ['netflix', 'bookmyshow', 'hotstar'],
    'Fuel': ['petrol', 'diesel', 'fuel', 'indianoil'],
    'Utilities': ['wifi', 'electricity', 'gas', 'broadband'],
    'Health': ['pharmacy', 'hospital', 'clinic'],
    'Rent': ['rent', 'landlord'],
}
essentials = ['Groceries', 'Utilities', 'Fuel', 'Health', 'Rent']

# --- Categorization Logic ---
def categorize(description):
    desc = str(description).lower()
    for cat, keywords in category_keywords.items():
        if any(k in desc for k in keywords):
            return cat
    return 'Other'

# --- Begin Analysis ---
if uploaded_file:
    df = pd.read_csv(uploaded_file)
    df.columns = df.columns.str.strip()
    
    if not {'Date', 'Description', 'Amount'}.issubset(df.columns):
        st.error("CSV must have 'Date', 'Description', 'Amount'.")
        st.stop()

    df.dropna(subset=['Date', 'Description', 'Amount'], inplace=True)
    df['Amount'] = pd.to_numeric(df['Amount'], errors='coerce')
    df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
    df.dropna(subset=['Date', 'Amount'], inplace=True)

    df['Category'] = df['Description'].apply(categorize)

    # --- Sidebar Filters ---
    st.sidebar.header("🎯 Filters and Tools")
    budget = st.sidebar.number_input("Set Budget (₹)", value=15000, step=500)
    show_essentials = st.sidebar.checkbox("Show Essentials Only", value=False)

    date_range = st.sidebar.date_input("Filter by Date", [df['Date'].min(), df['Date'].max()])
    if len(date_range) == 2:
        df = df[(df['Date'] >= pd.to_datetime(date_range[0])) & (df['Date'] <= pd.to_datetime(date_range[1]))]

    if show_essentials:
        df = df[df['Category'].isin(essentials)]

    # --- Budget Status ---
    total = df['Amount'].sum()
    status = "🟢 Under Budget" if total <= budget else "🔴 Over Budget"
    st.metric("Total Spent", f"₹{total:,.2f}", help="Total spend after applying filters")
    st.metric("Budget Status", status, delta=f"₹{total - budget:,.0f}")

    # --- 📊 Expense Statistics ---
    st.subheader("📊 Expense Statistics")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("📈 Max Spend", f"₹{df['Amount'].max():,.0f}")
    col2.metric("📉 Min Spend", f"₹{df['Amount'].min():,.0f}")
    col3.metric("📊 Avg Spend", f"₹{df['Amount'].mean():,.0f}")
    col4.metric("🔁 Std Dev", f"₹{df['Amount'].std():.2f}")

    # --- 🧾 Spending by Category ---
    st.subheader("🧾 Spending by Category")
    category_totals = df.groupby('Category')['Amount'].sum()
    fig1, ax1 = plt.subplots(facecolor="black")
    ax1.set_facecolor("black")
    ax1.pie(category_totals, labels=category_totals.index, autopct='%1.1f%%', startangle=90,
            textprops={'color':"white"})
    ax1.axis('equal')
    st.pyplot(fig1)

    # --- 📅 Weekly Spending Trend ---
    st.subheader("📅 Weekly Spending Trend")
    df['Week'] = df['Date'].dt.isocalendar().week
    weekly = df.groupby('Week')['Amount'].sum()
    st.line_chart(weekly)

    # --- 🏪 Top Vendors ---
    st.subheader("🏪 Top Vendors")
    top_vendors = df['Description'].value_counts().head(10)
    st.bar_chart(top_vendors)

    # --- 📍 Location-based Spend ---
    st.subheader("📍 Location-based Spend")
    df['LocationTag'] = df['Description'].apply(lambda x: x.split()[0] if isinstance(x, str) else 'Unknown')
    loc_spend = df.groupby('LocationTag')['Amount'].sum().head(8)
    st.bar_chart(loc_spend)

    # --- 💳 Payment Insights ---
    st.subheader("💳 Payment Insights")
    df['SpendType'] = df['Amount'].apply(lambda x: 'High (>2000)' if x > 2000 else 'Low (<=2000)')
    spend_type_count = df['SpendType'].value_counts()
    st.bar_chart(spend_type_count)

    # --- 🔁 Recurring Transactions ---
    st.subheader("🔁 Recurring Transactions")
    recurring = df['Description'].value_counts()
    recurring = recurring[recurring > 1]
    if not recurring.empty:
        st.table(recurring.reset_index().rename(columns={'index': 'Vendor', 'Description': 'Occurrences'}))
    else:
        st.info("No recurring transactions found.")

    # --- ✏️ Edit Misclassified Categories ---
    st.subheader("✏️ Edit Misclassified Categories")
    edit_row = st.selectbox("Choose a transaction to reclassify", df['Description'].unique())
    new_cat = st.selectbox("New category", list(category_keywords.keys()) + ['Other'])
    if st.button("Update Category"):
        df.loc[df['Description'] == edit_row, 'Category'] = new_cat
        st.success(f"Updated category for: {edit_row}")
        # Refresh category totals after update
        category_totals = df.groupby('Category')['Amount'].sum()
        fig1, ax1 = plt.subplots(facecolor="black")
        ax1.set_facecolor("black")
        ax1.pie(category_totals, labels=category_totals.index, autopct='%1.1f%%', startangle=90,
                textprops={'color':"white"})
        ax1.axis('equal')
        st.pyplot(fig1)

    # --- 💡 Smart Advice ---
    st.subheader("💡 Smart Advice")
    tips = []
    if category_totals.get('Shopping', 0) > 3000:
        tips.append("🛍️ You're spending a lot on shopping. Try to limit discretionary purchases.")
    if category_totals.get('Food', 0) > 2000:
        tips.append("🍟 Too much food delivery. Try cooking at home more.")
    if recurring.shape[0] > 3:
        tips.append("🔁 You have many recurring charges. Audit your subscriptions.")
    if total > budget:
        tips.append("📉 You're over budget. Set daily limits or use expense tracking apps.")
    if not tips:
        tips.append("✅ You're spending wisely. Great job!")
    for tip in tips:
        st.write("- " + tip)

    # --- ⬇️ Download Processed File ---
    st.download_button("⬇️ Download Analyzed CSV", df.to_csv(index=False), "analyzed_transactions.csv")

    # --- 📄 Full Transaction Table ---
    st.subheader("📄 Full Transaction Table")
    st.dataframe(df[['Date', 'Description', 'Amount', 'Category']])


