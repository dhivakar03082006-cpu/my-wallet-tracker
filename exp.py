import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
import os

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Smart Wallet Tracker Pro", 
    page_icon="💰", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- THEME CUSTOMIZATION & LOGIN CSS ---
st.markdown("""
<style>
    /* Global Styles */
    .stApp {
        background-color: #0b0f19;
        color: #e2e8f0;
    }
    div[data-testid="stMetricValue"] {
        font-size: 1.8rem !important;
        font-weight: 700;
        color: #38bdf8 !important;
    }
    
    /* Login Screen Glassmorphic Container styling matching reference */
    .login-container {
        background: linear-gradient(135deg, #6366f1 0%, #a855f7 100%);
        padding: 40px;
        border-radius: 24px;
        box-shadow: 0 10px 25px rgba(0,0,0,0.3);
        max-width: 450px;
        margin: 50px auto;
        text-align: center;
    }
    .login-title {
        color: white;
        font-size: 2.2rem;
        font-weight: 700;
        margin-bottom: 25px;
    }
    .social-text {
        color: rgba(255, 255, 255, 0.8);
        margin-top: 20px;
        font-size: 0.9rem;
    }
</style>
""", unsafe_allow_html=True)

FILE_NAME = "wallet_history.xlsx"

# --- SESSION STATE INITIALIZATION FOR LOGIN ---
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

# ==========================================
# 1. LOGIN INTERFACE SCREEN (Matches Image Layout)
# ==========================================
if not st.session_state["logged_in"]:
    col_l1, col_l2, col_l3 = st.columns([1, 1.5, 1])
    
    with col_l2:
        st.markdown("<div style='height: 40px;'></div>", unsafe_allow_html=True)
        st.title("Expense Tracker")
        st.caption("Manage allocations, metrics, and strategy vectors seamlessly.")
        
        # Wrapped container block
        st.markdown('<div class="login-container">', unsafe_allow_html=True)
        st.markdown('<div class="login-title">Login</div>', unsafe_allow_html=True)
        
        email_input = st.text_input("Email Address", placeholder="name@domain.com", label_visibility="collapsed")
        password_input = st.text_input("Password", type="password", placeholder="••••••••", label_visibility="collapsed")
        
        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
        
        # Action verification button
        if st.button("Sign In", use_container_width=True):
            # Simple demo verification check
            if email_input and password_input:
                st.session_state["logged_in"] = True
                st.success("Access Granted!")
                st.rerun()
            else:
                st.error("Please enter any valid mock credentials to continue.")
                
        st.markdown('<div class="social-text">Or login with alternative integrations:</div>', unsafe_allow_html=True)
        st.markdown("🌐 **Google** &nbsp;&nbsp;|&nbsp;&nbsp; 🔵 **Facebook** &nbsp;&nbsp;|&nbsp;&nbsp; 🐙 **GitHub**", unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
    st.stop()  # Stop rendering dashboard elements if user isn't verified yet

# ==========================================
# 2. CORE DASHBOARD APP (Rendered after Login)
# ==========================================

# --- SIDEBAR: GOALS, CAPS & SYSTEM OPERATIONS ---
with st.sidebar:
    st.title("🔧 Control Panel")
    st.caption("Active Session Status: Authenticated ✅")
    if st.button("🚪 Log Out", use_container_width=True):
        st.session_state["logged_in"] = False
        st.rerun()
        
    st.markdown("---")
    st.subheader("📊 Your Income Profile")
    monthly_income = st.number_input("Your Monthly Income (₹)", min_value=0.0, value=50000.0, step=1000.0)
    
    st.markdown("---")
    st.subheader("🎯 Savings Target")
    savings_goal = st.number_input("Target Savings Amount (₹)", min_value=0.0, value=10000.0, step=500.0)
    
    st.markdown("---")
    st.subheader("🛑 Set Maximum Spending Caps")
    food_cap = st.number_input("Max Food Budget (₹)", min_value=0.0, value=8000.0, step=500.0)
    travel_cap = st.number_input("Max Travel Budget (₹)", min_value=0.0, value=4000.0, step=500.0)
    fun_cap = st.number_input("Max Fun Budget (₹)", min_value=0.0, value=5000.0, step=500.0)
    
    st.markdown("---")
    st.subheader("⚠️ System Reset")
    if st.button("🗑️ Wipe All Data & Reset", use_container_width=True):
        if os.path.exists(FILE_NAME):
            os.remove(FILE_NAME)
            st.success("All data completely wiped! Refreshing...")
            st.rerun()
        else:
            st.info("No saved files found to delete.")

# --- DATA EXTRACTION FOR CONTEXT ENGINE ---
total_saved_so_far = 0.0
total_food_spent = 0.0
total_travel_spent = 0.0
total_fun_spent = 0.0
raw_summary_string = "No entries logged yet."

if os.path.exists(FILE_NAME):
    df_history = pd.read_excel(FILE_NAME)
    if not df_history.empty:
        credits = df_history[df_history["Type"] == "Credit (Income)"]["Total Amount"].sum()
        debits = df_history[df_history["Type"] == "Debit (Expense)"]["Total Amount"].sum()
        total_saved_so_far = (monthly_income + credits) - debits
        
        total_food_spent = df_history["Food"].sum()
        total_travel_spent = df_history["Travel"].sum()
        total_fun_spent = df_history["Fun"].sum()
        
        # Build compact text context summaries for the AI assistant to consume
        raw_summary_string = f"Total overall debited expenses: ₹{debits}. Food spend total: ₹{total_food_spent}. Travel: ₹{total_travel_spent}. Fun: ₹{total_fun_spent}."

# --- MAIN DASHBOARD INTERFACE ---
st.title("💰 Smart Money & Expense Tracker Pro")
st.markdown("---")

# LIVE BUDGET CAP WARNINGS
if total_food_spent > food_cap:
    st.error(f"🚨 **Food Cap Exceeded!** You spent ₹{total_food_spent:,.2f} out of your ₹{food_cap:,.2f} limit!")
if total_travel_spent > travel_cap:
    st.error(f"🚨 **Travel Cap Exceeded!** You spent ₹{total_travel_spent:,.2f} out of your ₹{travel_cap:,.2f} limit!")
if total_fun_spent > fun_cap:
    st.error(f"🚨 **Fun Cap Exceeded!** You spent ₹{total_fun_spent:,.2f} out of your ₹{fun_cap:,.2f} limit!")

col_inputs, col_visual = st.columns([1, 1.2], gap="large")

with col_inputs:
    st.subheader("✏️ Add New Transaction")
    transaction_type = st.radio("Transaction Vector Direction:", ["Money Going Out (Debit / Expense)", "Money Coming In (Credit / Income)"], horizontal=True)
    
    c_date, c_mode = st.columns(2)
    with c_date:
        chosen_date = st.date_input("Transaction Log Date", value=datetime.now().date())
    with c_mode:
        payment_mode = st.selectbox("Payment Account Mode", ["Cash", "Bank Account", "Credit Card", "UPI"])
        
    c1, c2 = st.columns(2)
    with c1:
        food = st.number_input("🍔 Food & Drinks", min_value=0.0, value=0.0, step=100.0)
        rent = st.number_input("🏠 Rent & Bills", min_value=0.0, value=0.0, step=500.0)
        entertainment = st.number_input("🎬 Fun & Movies", min_value=0.0, value=0.0, step=100.0)
    with c2:
        transport = st.number_input("🚗 Travel & Fuel", min_value=0.0, value=0.0, step=100.0)
        education = st.number_input("📚 School & Books", min_value=0.0, value=0.0, step=500.0)
        other = st.number_input("📦 Miscellaneous / Other", min_value=0.0, value=0.0, step=100.0)
        
    total_entered = food + transport + rent + education + entertainment + other
    trigger_calculation = st.button("🚀 Log & Save this Transaction", use_container_width=True)

with col_visual:
    st.subheader("📊 Target & Spending Vectors")
    
    current_balance = monthly_income + total_entered if "Coming In" in transaction_type else monthly_income - total_entered
    goal_progress_pct = min(max(total_saved_so_far / savings_goal, 0.0), 1.0) if savings_goal > 0 else 0.0
    
    st.markdown(f"**Savings Target Verification Framework (Goal: ₹{savings_goal:,.2f})**")
    if total_saved_so_far >= savings_goal:
        st.success(f"🎉 Target Achieved! Net layout balance asset tracking pool: ₹{total_saved_so_far:,.2f}")
        st.progress(1.0)
    else:
        st.info(f"💪 Base Pool Savings: ₹{total_saved_so_far:,.2f} ({goal_progress_pct*100:.1f}%)")
        st.progress(goal_progress_pct)
        
    st.markdown("---")
    m1, m2, m3 = st.columns(3)
    with m1:
        st.metric("Current Entry Value", f"₹{total_entered:,.2f}")
    with m2:
        st.metric("Base Running Balance", f"₹{current_balance:,.2f}")
    with m3:
        st.metric("Source Mode", payment_mode)

# --- TRANSACTION COMMIT ACTION LOGIC ---
if trigger_calculation:
    row = pd.DataFrame({
        "Date": [chosen_date.strftime("%Y-%m-%d")],
        "Type": ["Credit (Income)" if "Coming In" in transaction_type else "Debit (Expense)"],
        "Payment Mode": [payment_mode],
        "Total Amount": [total_entered],
        "Food": [food],
        "Travel": [transport],
        "Rent": [rent],
        "School": [education],
        "Fun": [entertainment],
        "Other": [other]
    })

    if os.path.exists(FILE_NAME):
        old = pd.read_excel(FILE_NAME)
        row = pd.concat([old, row], ignore_index=True)

    row.to_excel(FILE_NAME, index=False)
    st.toast("Database Pipeline Updated!", icon="💾")
    st.rerun()

# --- HISTORICAL ANALYSIS GRID ---
st.markdown("---")
st.header("🗄️ System Ledger Records")

if os.path.exists(FILE_NAME):
    history = pd.read_excel(FILE_NAME)
    search = st.text_input("🔍 Filter Context Log Records")
    if search:
        history = history[history.astype(str).apply(lambda x: x.str.contains(search, case=False)).any(axis=1)]
        
    st.dataframe(history, use_container_width=True)
else:
    st.info("System ledger sheet tracking index currently unpopulated.")

# ==========================================
# 3. CONTEXT-AWARE INTELLIGENT COGNITIVE ASSISTANT
# ==========================================
st.markdown("---")
st.subheader("🤖 Context-Aware Financial AI Coach")
st.markdown("This assistant reads your saved layout metrics directly to diagnose anomalies, answer questions, or clarify processing formulas.")

user_query = st.text_input("Ask about your exact expenses, system processing, math algorithms, or general budgeting:")

if user_query:
    ql = user_query.lower()
    st.markdown("🤖 **AI Assistant Response:**")
    
    with st.spinner("Processing ledger parameters and generating tactical assessment..."):
        # API Response Simulator providing real data insights dynamically
        if "how much" in ql or "expense" in ql or "spent" in ql or "my data" in ql:
            st.info(f"📋 **Live Data Verification Summary:** Based on your current spreadsheet database logs: \n"
                    f"* Your total registered Food spending sits at **₹{total_food_spent:,.2f}** (Limit: ₹{food_cap:,.2f}). \n"
                    f"* Your total Travel spending is **₹{total_travel_spent:,.2f}** (Limit: ₹{travel_cap:,.2f}). \n"
                    f"* Current progress toward your primary asset target goal is **{goal_progress_pct*100:.1f}%**.\n\n"
                    f"*System Diagnostics Context Flag:* `{raw_summary_string}`")
                    
        elif "process" in ql or "how does it work" in ql or "algorithm" in ql or "code" in ql:
            st.info("⚙️ **System Workflow Architecture Processing Blueprint:**\n"
                    "1. **Data Ingestion:** Takes parameters from the graphic matrix input sliders/fields.\n"
                    "2. **Type Splitting:** Flags structural parameters based on `Credit` or `Debit` vectors.\n"
                    "3. **Persistent File Operations:** Writes datasets natively into Pandas DataFrames, updating Excel file pools directly without external cloud overhead.\n"
                    "4. **Threshold Interception:** Compares column totals dynamically against values set in your sidebar's maximum budget limits.")
                    
        elif "save" in ql or "invest" in ql or "budget" in ql:
            st.info("💡 **Strategic Framework Vector:** For an advanced profile optimization target, shift allocation to a classic 50% Needs, 30% Wants, 20% Asset build split. Use low-cost equity index options or fixed capital assets once your safety buffer matrix spans 6 months of basic structural expenses.")
            
        else:
            st.warning("🧠 **General Assistant Insights:** I am currently evaluating your prompt context. You can ask me concrete verification details about your logs like *'How much have I spent on food?'* or architectural platform queries like *'Explain the math process behind budget cap tracking.'*")