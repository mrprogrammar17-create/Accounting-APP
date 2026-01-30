import streamlit as st
import pandas as pd
from datetime import date, datetime, timedelta
import json
import os
from pathlib import Path

# ========================
# DATABASE SETUP
# ========================
DATA_DIR = Path("./data")
DATA_DIR.mkdir(exist_ok=True)

def load_user_data(username):
    """Load user data from JSON file"""
    user_file = DATA_DIR / f"{username}.json"
    if user_file.exists():
        with open(user_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {
        "customers": [], 
        "suppliers": [],
        "raw_materials": [],
        "finished_goods": [],
        "stock_in": [],
        "stock_out": [],
        "conversions": [],
        "purchases": [],
        "sales": [],
        "last_login": str(datetime.now())
    }

def save_user_data(username, data):
    """Save user data to JSON file"""
    user_file = DATA_DIR / f"{username}.json"
    with open(user_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def load_all_users():
    """Load list of all registered users"""
    users_file = DATA_DIR / "users.json"
    if users_file.exists():
        with open(users_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_all_users(users):
    """Save list of registered users"""
    users_file = DATA_DIR / "users.json"
    with open(users_file, 'w', encoding='utf-8') as f:
        json.dump(users, f, indent=4)

# ========================
# SESSION STATE INIT
# ========================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user = None

if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False

if "selected_menu" not in st.session_state:
    st.session_state.selected_menu = "dashboard"

if "currency" not in st.session_state:
    st.session_state.currency = "PKR"

# ========================
# CURRENCY CONVERSION
# ========================
def convert_currency(amount, from_curr="PKR", to_curr="PKR"):
    """Convert between currencies"""
    # Conversion rates (PKR to other currencies)
    rates = {
        "PKR": 1.0,
        "USD": 0.0036,
        "EUR": 0.0034,
        "GBP": 0.0028,
        "INR": 0.30
    }
    if from_curr == to_curr:
        return amount
    # Convert to PKR first if needed
    if from_curr != "PKR":
        amount = amount / rates[from_curr]
    return amount * rates[to_curr]

def format_currency(amount, currency="PKR"):
    """Format amount with currency symbol"""
    symbols = {
        "PKR": "₨",
        "USD": "$",
        "EUR": "€",
        "GBP": "£",
        "INR": "₹"
    }
    return f"{symbols.get(currency, currency)}{amount:,.2f} {currency}"

# ========================
# PAGE CONFIG
# ========================
st.set_page_config(
    page_title="📊 ERP System",
    layout="wide",
    page_icon="📊",
    initial_sidebar_state="expanded",
    menu_items={
        "About": "### Professional ERP & Accounting Management System\n\nManage inventory, purchases, sales, and accounting with ease."
    }
)

# ========================
# STYLING
# ========================
def apply_styling(dark_mode):
    if dark_mode:
        css = """
        <style>
        .stApp { background: linear-gradient(135deg, #1a1a1a 0%, #2d2d2d 100%); color: #e0e0e0; }
        [data-testid="stSidebar"] { background: linear-gradient(180deg, #0f0f0f 0%, #1a1a1a 100%); border-right: 3px solid #4a9eff; }
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] { color: #e0e0e0; }
        h1, h2, h3, h4, h5, h6 { color: #4a9eff !important; }
        [data-testid="stMetricValue"] { color: #4a9eff !important; font-weight: bold; }
        [data-testid="stMetricLabel"] { color: #b0b0b0 !important; }
        input, select, textarea { background-color: #2d2d2d !important; color: #e0e0e0 !important; border: 1px solid #3a3a3a !important; }
        .stButton > button { background: linear-gradient(90deg, #4a9eff 0%, #2e7dd9 100%) !important; color: white !important; border: none !important; font-weight: bold; transition: all 0.3s ease; }
        .stButton > button:hover { background: linear-gradient(90deg, #5eabff 0%, #3e8de9 100%) !important; transform: translateY(-2px); box-shadow: 0 5px 15px rgba(74, 158, 255, 0.4) !important; }
        [data-testid="stRadio"] label { color: #e0e0e0 !important; }
        hr { border-color: #3a3a3a !important; }
        [data-testid="stDataFrame"] { background-color: #2d2d2d !important; }
        .stSuccess { background-color: #1a3d2d !important; color: #4ade80 !important; }
        .stError { background-color: #3d1a1a !important; color: #ff6b6b !important; }
        .stInfo { background-color: #1a2d3d !important; color: #4a9eff !important; }
        .stWarning { background-color: #3d2d1a !important; color: #ffa500 !important; }
        p, span, label { color: #e0e0e0 !important; }
        .stForm { background-color: #262626 !important; padding: 20px; border-radius: 10px; border: 1px solid #3a3a3a !important; }
        .custom-header { background: linear-gradient(90deg, #4a9eff 0%, #2e7dd9 100%); padding: 20px; border-radius: 10px; margin-bottom: 20px; }
        .menu-item { padding: 10px; margin: 5px 0; border-radius: 8px; background-color: #262626; border-left: 4px solid #4a9eff; }
        </style>
        """
    else:
        css = """
        <style>
        .stApp { background: linear-gradient(135deg, #f5f5f5 0%, #ffffff 100%); color: #2c3e50; }
        [data-testid="stSidebar"] { background: linear-gradient(180deg, #ffffff 0%, #f0f0f0 100%); border-right: 3px solid #16a085; }
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] { color: #2c3e50; }
        h1, h2, h3, h4, h5, h6 { color: #16a085 !important; }
        [data-testid="stMetricValue"] { color: #16a085 !important; font-weight: bold; }
        [data-testid="stMetricLabel"] { color: #555555 !important; }
        input, select, textarea { background-color: #ffffff !important; color: #2c3e50 !important; border: 1px solid #bdc3c7 !important; }
        .stButton > button { background: linear-gradient(90deg, #16a085 0%, #117a65 100%) !important; color: white !important; border: none !important; font-weight: bold; transition: all 0.3s ease; }
        .stButton > button:hover { background: linear-gradient(90deg, #1bbb8d 0%, #159f7f 100%) !important; transform: translateY(-2px); box-shadow: 0 5px 15px rgba(22, 160, 133, 0.4) !important; }
        [data-testid="stRadio"] label { color: #2c3e50 !important; }
        hr { border-color: #e0e0e0 !important; }
        [data-testid="stDataFrame"] { background-color: #ffffff !important; }
        .stSuccess { background-color: #d4edda !important; color: #155724 !important; }
        .stError { background-color: #f8d7da !important; color: #721c24 !important; }
        .stInfo { background-color: #d1ecf1 !important; color: #0c5460 !important; }
        .stWarning { background-color: #fff3cd !important; color: #856404 !important; }
        p, span, label { color: #2c3e50 !important; }
        .stForm { background-color: #f9f9f9 !important; padding: 20px; border-radius: 10px; border: 1px solid #e0e0e0 !important; }
        .custom-header { background: linear-gradient(90deg, #16a085 0%, #117a65 100%); padding: 20px; border-radius: 10px; margin-bottom: 20px; color: white; }
        .menu-item { padding: 10px; margin: 5px 0; border-radius: 8px; background-color: #f9f9f9; border-left: 4px solid #16a085; }
        </style>
        """
    st.markdown(css, unsafe_allow_html=True)

apply_styling(st.session_state.dark_mode)

# ========================
# THEME TOGGLE
# ========================
st.sidebar.markdown("---")
col1, col2 = st.sidebar.columns([3, 1])
with col1:
    st.sidebar.markdown("**🎨 Theme**")
with col2:
    if st.sidebar.button("🌓", help="Toggle Dark/Light Mode", key="theme_toggle"):
        st.session_state.dark_mode = not st.session_state.dark_mode
        st.rerun()

theme_label = "🌙 Dark Mode" if st.session_state.dark_mode else "☀️ Light Mode"
st.sidebar.markdown(f"*{theme_label}*")

st.sidebar.markdown("---")
st.sidebar.markdown("**💱 Currency**")
st.session_state.currency = st.sidebar.selectbox(
    "Select Currency",
    ["PKR", "USD", "EUR", "GBP", "INR"],
    index=0,
    label_visibility="collapsed",
    key="currency_select"
)
st.sidebar.markdown(f"*Current: {st.session_state.currency}*")
st.sidebar.markdown("---")

# ========================
# LOGIN / SIGNUP
# ========================
if not st.session_state.logged_in:
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("<h1 style='text-align: center;'>📊 ERP System</h1>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center;'>Professional Accounting & Inventory Management</p>", unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["🔑 Login", "📝 Sign Up"])
        
        with tab1:
            st.markdown("### Login to Your Account")
            login_user = st.text_input("👤 Username", placeholder="Enter your username", key="login_username")
            login_pass = st.text_input("🔒 Password", placeholder="Enter password", type="password", key="login_password")
            
            if st.button("✅ Login", use_container_width=True, key="login_btn"):
                users = load_all_users()
                user_found = False
                for user in users:
                    if user["username"] == login_user and user["password"] == login_pass:
                        st.session_state.logged_in = True
                        st.session_state.user = login_user
                        
                        # Update last login
                        user_data = load_user_data(login_user)
                        user_data["last_login"] = str(datetime.now())
                        save_user_data(login_user, user_data)
                        
                        user_found = True
                        st.success(f"✅ Welcome back, **{login_user}**! 🎉")
                        st.balloons()
                        st.rerun()
                
                if not user_found:
                    st.error("❌ Invalid username or password!")
        
        with tab2:
            st.markdown("### Create New Account")
            signup_user = st.text_input("👤 Username", placeholder="Choose a username", key="signup_username")
            signup_pass = st.text_input("🔒 Password", placeholder="Create a password", type="password", key="signup_password")
            signup_pass_confirm = st.text_input("🔒 Confirm Password", placeholder="Confirm password", type="password", key="signup_confirm")
            
            if st.button("✅ Sign Up", use_container_width=True, key="signup_btn"):
                if not signup_user.strip():
                    st.error("❌ Username cannot be empty!")
                elif len(signup_pass) < 4:
                    st.error("❌ Password must be at least 4 characters!")
                elif signup_pass != signup_pass_confirm:
                    st.error("❌ Passwords do not match!")
                else:
                    users = load_all_users()
                    if any(u["username"] == signup_user for u in users):
                        st.error("❌ Username already exists!")
                    else:
                        users.append({"username": signup_user, "password": signup_pass})
                        save_all_users(users)
                        save_user_data(signup_user, {
                            "customers": [], 
                            "suppliers": [],
                            "raw_materials": [],
                            "finished_goods": [],
                            "stock_in": [],
                            "stock_out": [],
                            "conversions": [],
                            "purchases": [],
                            "sales": [],
                            "last_login": str(datetime.now())
                        })
                        st.success(f"✅ Account created! Please login.")

# ========================
# MAIN APP
# ========================
else:
    user_data = load_user_data(st.session_state.user)
    
    # Header
    header_color = "#4a9eff" if st.session_state.dark_mode else "#16a085"
    st.markdown(f"<div class='custom-header'><h1 style='color: white; text-align: center; margin: 0;'>📊 ERP System</h1><p style='color: white; text-align: center; margin: 5px 0;'>Welcome, <b>{st.session_state.user}</b></p></div>", unsafe_allow_html=True)
    
    # Sidebar Menu
    st.sidebar.markdown(f"<h3 style='color: {header_color};'>👤 {st.session_state.user}</h3>", unsafe_allow_html=True)
    st.sidebar.markdown("---")
    
    # Main menu buttons
    with st.sidebar:
        st.markdown("### 📋 NAVIGATION")
        
        # Dashboard
        if st.button("📊 Dashboard", use_container_width=True, key="menu_dashboard"):
            st.session_state.selected_menu = "dashboard"
            st.rerun()
        
        st.markdown("---")
        st.markdown("**📦 INVENTORY**")
        if st.button("🌾 Raw Materials", use_container_width=True, key="menu_rm"):
            st.session_state.selected_menu = "raw_materials"
            st.rerun()
        if st.button("📦 Finished Goods", use_container_width=True, key="menu_fg"):
            st.session_state.selected_menu = "finished_goods"
            st.rerun()
        if st.button("📥 Stock In", use_container_width=True, key="menu_si"):
            st.session_state.selected_menu = "stock_in"
            st.rerun()
        if st.button("📤 Stock Out", use_container_width=True, key="menu_so"):
            st.session_state.selected_menu = "stock_out"
            st.rerun()
        if st.button("🔄 Conversion", use_container_width=True, key="menu_conv"):
            st.session_state.selected_menu = "conversion"
            st.rerun()
        
        st.markdown("---")
        st.markdown("**💼 BUSINESS**")
        if st.button("🛒 Purchases", use_container_width=True, key="menu_purch"):
            st.session_state.selected_menu = "purchases"
            st.rerun()
        if st.button("➕ New Purchase", use_container_width=True, key="menu_new_purch"):
            st.session_state.selected_menu = "new_purchase"
            st.rerun()
        if st.button("💰 Sales", use_container_width=True, key="menu_sales"):
            st.session_state.selected_menu = "sales"
            st.rerun()
        if st.button("➕ New Sale", use_container_width=True, key="menu_new_sales"):
            st.session_state.selected_menu = "new_sales"
            st.rerun()
        if st.button("👥 Customers", use_container_width=True, key="menu_cust"):
            st.session_state.selected_menu = "customers"
            st.rerun()
        if st.button("🏢 Suppliers", use_container_width=True, key="menu_supp"):
            st.session_state.selected_menu = "suppliers"
            st.rerun()
        
        st.markdown("---")
        st.markdown("**📚 ACCOUNTING**")
        if st.button("📖 Ledger", use_container_width=True, key="menu_ledger"):
            st.session_state.selected_menu = "ledger"
            st.rerun()
        if st.button("⚖️ Trial Balance", use_container_width=True, key="menu_tb"):
            st.session_state.selected_menu = "trial_balance"
            st.rerun()
        if st.button("💹 P&L", use_container_width=True, key="menu_pl"):
            st.session_state.selected_menu = "profit_loss"
            st.rerun()
        if st.button("📋 Balance Sheet", use_container_width=True, key="menu_bs"):
            st.session_state.selected_menu = "balance_sheet"
            st.rerun()
        if st.button("📊 Inv. Closing", use_container_width=True, key="menu_ic"):
            st.session_state.selected_menu = "inventory_closing"
            st.rerun()
        if st.button("⏳ Aging Reports", use_container_width=True, key="menu_aging"):
            st.session_state.selected_menu = "aging_reports"
            st.rerun()
        
        st.markdown("---")
        st.markdown("**⚙️ SETTINGS**")
        if st.button("👤 Last Login", use_container_width=True, key="menu_lastlogin"):
            st.session_state.selected_menu = "last_login"
            st.rerun()
        if st.button("🔐 Change Password", use_container_width=True, key="menu_pwd"):
            st.session_state.selected_menu = "change_pwd"
            st.rerun()
        
        st.markdown("---")
        if st.button("🚪 Logout", use_container_width=True, key="logout_btn"):
            st.session_state.logged_in = False
            st.session_state.user = None
            st.session_state.selected_menu = "dashboard"
            st.rerun()
    
    # ========================
    # PAGE ROUTING
    # ========================
    
    # DASHBOARD
    if st.session_state.selected_menu == "dashboard":
        st.markdown("---")
        st.markdown("### 📊 System Dashboard")
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("👥 Customers", len(user_data.get("customers", [])))
        with col2:
            st.metric("🏢 Suppliers", len(user_data.get("suppliers", [])))
        with col3:
            st.metric("📦 Raw Materials", len(user_data.get("raw_materials", [])))
        with col4:
            st.metric("📦 Finished Goods", len(user_data.get("finished_goods", [])))
        
        st.markdown("---")
        st.markdown("### 📈 Quick Stats")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("📥 Stock In", len(user_data.get("stock_in", [])))
        with col2:
            st.metric("📤 Stock Out", len(user_data.get("stock_out", [])))
        with col3:
            st.metric("🛒 Purchases", len(user_data.get("purchases", [])))
        with col4:
            st.metric("💰 Sales", len(user_data.get("sales", [])))
    
    # ========================
    # INVENTORY MODULES
    # ========================
    
    elif st.session_state.selected_menu == "raw_materials":
        st.markdown("### 🌾 Raw Materials Management")
        tab1, tab2 = st.tabs(["➕ Add Item", "📋 View Items"])
        
        with tab1:
            with st.form("rm_form"):
                col1, col2 = st.columns(2)
                with col1:
                    rm_name = st.text_input("Item Name")
                    rm_quantity = st.number_input("Quantity", min_value=0.0)
                with col2:
                    rm_unit = st.text_input("Unit (kg, liters, etc)")
                    rm_price = st.number_input("Unit Price", min_value=0.0)
                
                if st.form_submit_button("✅ Add Raw Material"):
                    if rm_name:
                        raw_materials = user_data.get("raw_materials", [])
                        raw_materials.append({
                            "name": rm_name,
                            "quantity": rm_quantity,
                            "unit": rm_unit,
                            "price": rm_price,
                            "total_value": rm_quantity * rm_price,
                            "date": str(date.today())
                        })
                        user_data["raw_materials"] = raw_materials
                        save_user_data(st.session_state.user, user_data)
                        st.success("✅ Raw Material added successfully! — تفصیل کامیابی سے محفوظ ہوگئی!")
                        st.rerun()
        
        with tab2:
            raw_materials = user_data.get("raw_materials", [])
            if raw_materials:
                df_rm = pd.DataFrame(raw_materials)
                st.dataframe(df_rm, use_container_width=True, hide_index=True)
                st.metric("Total Raw Materials Value", f"₹{df_rm['total_value'].sum():,.2f}")
            else:
                st.info("No raw materials added yet.")
    
    elif st.session_state.selected_menu == "finished_goods":
        st.markdown("### 📦 Finished Goods Management")
        tab1, tab2 = st.tabs(["➕ Add Item", "📋 View Items"])
        
        with tab1:
            with st.form("fg_form"):
                col1, col2 = st.columns(2)
                with col1:
                    fg_name = st.text_input("Product Name")
                    fg_quantity = st.number_input("Quantity", min_value=0.0)
                with col2:
                    fg_unit = st.text_input("Unit")
                    fg_price = st.number_input("Selling Price", min_value=0.0)
                
                if st.form_submit_button("✅ Add Finished Good"):
                    if fg_name:
                        finished_goods = user_data.get("finished_goods", [])
                        finished_goods.append({
                            "name": fg_name,
                            "quantity": fg_quantity,
                            "unit": fg_unit,
                            "price": fg_price,
                            "total_value": fg_quantity * fg_price,
                            "date": str(date.today())
                        })
                        user_data["finished_goods"] = finished_goods
                        save_user_data(st.session_state.user, user_data)
                        st.success("✅ Finished Good added successfully! — تفصیل کامیابی سے محفوظ ہوگئی!")
                        st.rerun()
        
        with tab2:
            finished_goods = user_data.get("finished_goods", [])
            if finished_goods:
                df_fg = pd.DataFrame(finished_goods)
                st.dataframe(df_fg, use_container_width=True, hide_index=True)
                st.metric("Total Finished Goods Value", f"₹{df_fg['total_value'].sum():,.2f}")
            else:
                st.info("No finished goods added yet.")
    
    elif st.session_state.selected_menu == "stock_in":
        st.markdown("### 📥 Stock In Transactions")
        
        if st.button("➕ New Transaction", key="btn_stock_in"):
            st.session_state.add_stock_in = True
        
        if st.session_state.get("add_stock_in", False):
            with st.form("stock_in_form"):
                col1, col2 = st.columns(2)
                with col1:
                    item = st.text_input("Item Name")
                    quantity = st.number_input("Quantity", min_value=0.0)
                with col2:
                    unit = st.text_input("Unit")
                    price = st.number_input("Unit Price", min_value=0.0)
                
                notes = st.text_area("Notes")
                
                if st.form_submit_button("✅ Record Stock In"):
                    if item:
                        stock_in = user_data.get("stock_in", [])
                        stock_in.append({
                            "item": item,
                            "quantity": quantity,
                            "unit": unit,
                            "price": price,
                            "total": quantity * price,
                            "notes": notes,
                            "date": str(datetime.now())
                        })
                        user_data["stock_in"] = stock_in
                        save_user_data(st.session_state.user, user_data)
                        st.session_state.add_stock_in = False
                        st.success("✅ Stock In recorded successfully! — تفصیل کامیابی سے محفوظ ہوگئی!")
                        st.rerun()
        
        # View Stock In
        stock_in = user_data.get("stock_in", [])
        if stock_in:
            df_si = pd.DataFrame(stock_in)
            st.dataframe(df_si, use_container_width=True, hide_index=True)
            st.metric("Total Stock In Value", f"₹{df_si['total'].sum():,.2f}")
        else:
            st.info("No stock in transactions yet.")
    
    elif st.session_state.selected_menu == "stock_out":
        st.markdown("### 📤 Stock Out Transactions")
        
        if st.button("➕ New Transaction", key="btn_stock_out"):
            st.session_state.add_stock_out = True
        
        if st.session_state.get("add_stock_out", False):
            with st.form("stock_out_form"):
                col1, col2 = st.columns(2)
                with col1:
                    item = st.text_input("Item Name")
                    quantity = st.number_input("Quantity", min_value=0.0)
                with col2:
                    unit = st.text_input("Unit")
                    price = st.number_input("Unit Price", min_value=0.0)
                
                notes = st.text_area("Notes")
                
                if st.form_submit_button("✅ Record Stock Out"):
                    if item:
                        stock_out = user_data.get("stock_out", [])
                        stock_out.append({
                            "item": item,
                            "quantity": quantity,
                            "unit": unit,
                            "price": price,
                            "total": quantity * price,
                            "notes": notes,
                            "date": str(datetime.now())
                        })
                        user_data["stock_out"] = stock_out
                        save_user_data(st.session_state.user, user_data)
                        st.session_state.add_stock_out = False
                        st.success("✅ Stock Out recorded successfully! — تفصیل کامیابی سے محفوظ ہوگئی!")
                        st.rerun()
        
        # View Stock Out
        stock_out = user_data.get("stock_out", [])
        if stock_out:
            df_so = pd.DataFrame(stock_out)
            st.dataframe(df_so, use_container_width=True, hide_index=True)
            st.metric("Total Stock Out Value", f"₹{df_so['total'].sum():,.2f}")
        else:
            st.info("No stock out transactions yet.")
    
    elif st.session_state.selected_menu == "conversion":
        st.markdown("### 🔄 Production Conversion")
        with st.form("conversion_form"):
            col1, col2 = st.columns(2)
            with col1:
                input_item = st.text_input("Input Item")
                input_qty = st.number_input("Input Quantity", min_value=0.0)
            with col2:
                output_item = st.text_input("Output Item")
                output_qty = st.number_input("Output Quantity", min_value=0.0)
            
            notes = st.text_area("Production Notes")
            
            if st.form_submit_button("✅ Record Conversion"):
                if input_item and output_item:
                    conversions = user_data.get("conversions", [])
                    conversions.append({
                        "input_item": input_item,
                        "input_qty": input_qty,
                        "output_item": output_item,
                        "output_qty": output_qty,
                        "notes": notes,
                        "date": str(datetime.now())
                    })
                    user_data["conversions"] = conversions
                    save_user_data(st.session_state.user, user_data)
                    st.success("✅ Conversion recorded successfully! — تفصیل کامیابی سے محفوظ ہوگئی!")
                    st.rerun()
        
        # View Conversions
        conversions = user_data.get("conversions", [])
        if conversions:
            df_conv = pd.DataFrame(conversions)
            st.dataframe(df_conv, use_container_width=True, hide_index=True)
        else:
            st.info("No conversions recorded yet.")
    
    # ========================
    # BUSINESS MODULES
    # ========================
    
    elif st.session_state.selected_menu == "customers":
        st.markdown("### 👥 Customer Management")
        tab1, tab2 = st.tabs(["➕ Add Customer", "📋 View Customers"])
        
        with tab1:
            with st.form("customer_form"):
                col1, col2 = st.columns(2)
                with col1:
                    cust_name = st.text_input("Customer Name")
                    cust_phone = st.text_input("Phone")
                with col2:
                    cust_email = st.text_input("Email")
                    cust_address = st.text_input("Address")
                
                if st.form_submit_button("✅ Add Customer"):
                    if cust_name:
                        customers = user_data.get("customers", [])
                        customers.append({
                            "name": cust_name,
                            "phone": cust_phone,
                            "email": cust_email,
                            "address": cust_address,
                            "date": str(date.today())
                        })
                        user_data["customers"] = customers
                        save_user_data(st.session_state.user, user_data)
                        st.success("✅ Customer added successfully! — تفصیل کامیابی سے محفوظ ہوگئی!")
                        st.rerun()
        
        with tab2:
            customers = user_data.get("customers", [])
            if customers:
                df_cust = pd.DataFrame(customers)
                st.dataframe(df_cust, use_container_width=True, hide_index=True)
            else:
                st.info("No customers added yet.")
    
    elif st.session_state.selected_menu == "suppliers":
        st.markdown("### 🏢 Supplier Management")
        tab1, tab2 = st.tabs(["➕ Add Supplier", "📋 View Suppliers"])
        
        with tab1:
            with st.form("supplier_form"):
                col1, col2 = st.columns(2)
                with col1:
                    supp_name = st.text_input("Supplier Name")
                    supp_phone = st.text_input("Phone")
                with col2:
                    supp_email = st.text_input("Email")
                    supp_address = st.text_input("Address")
                
                if st.form_submit_button("✅ Add Supplier"):
                    if supp_name:
                        suppliers = user_data.get("suppliers", [])
                        suppliers.append({
                            "name": supp_name,
                            "phone": supp_phone,
                            "email": supp_email,
                            "address": supp_address,
                            "date": str(date.today())
                        })
                        user_data["suppliers"] = suppliers
                        save_user_data(st.session_state.user, user_data)
                        st.success("✅ Supplier added successfully! — تفصیل کامیابی سے محفوظ ہوگئی!")
                        st.rerun()
        
        with tab2:
            suppliers = user_data.get("suppliers", [])
            if suppliers:
                df_supp = pd.DataFrame(suppliers)
                st.dataframe(df_supp, use_container_width=True, hide_index=True)
            else:
                st.info("No suppliers added yet.")
    
    elif st.session_state.selected_menu == "purchases":
        st.markdown("### 🛒 Purchase Transactions")
        purchases = user_data.get("purchases", [])
        if purchases:
            df_purch = pd.DataFrame(purchases)
            st.dataframe(df_purch, use_container_width=True, hide_index=True)
            st.metric("Total Purchases", f"₹{df_purch['total'].sum():,.2f}")
        else:
            st.info("No purchases recorded yet.")
    
    elif st.session_state.selected_menu == "new_purchase":
        st.markdown("### ➕ Record New Purchase")
        with st.form("new_purchase_form"):
            col1, col2 = st.columns(2)
            with col1:
                purch_supplier = st.text_input("Supplier Name")
                purch_item = st.text_input("Item")
            with col2:
                purch_qty = st.number_input("Quantity", min_value=0.0)
                purch_price = st.number_input("Unit Price", min_value=0.0)
            
            purch_notes = st.text_area("Notes")
            
            if st.form_submit_button("✅ Record Purchase"):
                if purch_supplier and purch_item:
                    purchases = user_data.get("purchases", [])
                    purchases.append({
                        "supplier": purch_supplier,
                        "item": purch_item,
                        "quantity": purch_qty,
                        "price": purch_price,
                        "total": purch_qty * purch_price,
                        "notes": purch_notes,
                        "date": str(datetime.now())
                    })
                    user_data["purchases"] = purchases
                    save_user_data(st.session_state.user, user_data)
                    st.success("✅ Purchase recorded successfully! — تفصیل کامیابی سے محفوظ ہوگئی!")
                    st.rerun()
    
    elif st.session_state.selected_menu == "sales":
        st.markdown("### 💰 Sales Transactions")
        sales = user_data.get("sales", [])
        if sales:
            df_sales = pd.DataFrame(sales)
            st.dataframe(df_sales, use_container_width=True, hide_index=True)
            st.metric("Total Sales", f"₹{df_sales['total'].sum():,.2f}")
        else:
            st.info("No sales recorded yet.")
    
    elif st.session_state.selected_menu == "new_sales":
        st.markdown("### ➕ Record New Sale")
        with st.form("new_sale_form"):
            col1, col2 = st.columns(2)
            with col1:
                sale_customer = st.text_input("Customer Name")
                sale_item = st.text_input("Item")
            with col2:
                sale_qty = st.number_input("Quantity", min_value=0.0)
                sale_price = st.number_input("Unit Price", min_value=0.0)
            
            sale_notes = st.text_area("Notes")
            
            if st.form_submit_button("✅ Record Sale"):
                if sale_customer and sale_item:
                    sales = user_data.get("sales", [])
                    sales.append({
                        "customer": sale_customer,
                        "item": sale_item,
                        "quantity": sale_qty,
                        "price": sale_price,
                        "total": sale_qty * sale_price,
                        "notes": sale_notes,
                        "date": str(datetime.now())
                    })
                    user_data["sales"] = sales
                    save_user_data(st.session_state.user, user_data)
                    st.success("✅ Sale recorded successfully! — تفصیل کامیابی سے محفوظ ہوگئی!")
                    st.rerun()
    
    # ========================
    # ACCOUNTING MODULES
    # ========================
    
    elif st.session_state.selected_menu == "ledger":
        st.markdown("### 📖 General Ledger")
        
        # Combine all transactions
        all_transactions = []
        
        for purchase in user_data.get("purchases", []):
            all_transactions.append({
                "Date": purchase.get("date", ""),
                "Type": "Purchase",
                "Description": f"Purchase from {purchase.get('supplier', '')}",
                "Debit": purchase.get("total", 0),
                "Credit": 0
            })
        
        for sale in user_data.get("sales", []):
            all_transactions.append({
                "Date": sale.get("date", ""),
                "Type": "Sale",
                "Description": f"Sale to {sale.get('customer', '')}",
                "Debit": 0,
                "Credit": sale.get("total", 0)
            })
        
        if all_transactions:
            df_ledger = pd.DataFrame(all_transactions)
            df_ledger = df_ledger.sort_values("Date", ascending=False)
            st.dataframe(df_ledger, use_container_width=True, hide_index=True)
        else:
            st.info("No transactions in ledger yet.")
    
    elif st.session_state.selected_menu == "trial_balance":
        st.markdown("### ⚖️ Trial Balance")
        
        total_debits = sum(p.get("total", 0) for p in user_data.get("purchases", []))
        total_credits = sum(s.get("total", 0) for s in user_data.get("sales", []))
        
        # Convert to selected currency
        conv_debits = convert_currency(total_debits, "PKR", st.session_state.currency)
        conv_credits = convert_currency(total_credits, "PKR", st.session_state.currency)
        conv_difference = convert_currency(total_debits - total_credits, "PKR", st.session_state.currency)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Debits", format_currency(conv_debits, st.session_state.currency))
        with col2:
            st.metric("Total Credits", format_currency(conv_credits, st.session_state.currency))
        with col3:
            st.metric("Difference", format_currency(conv_difference, st.session_state.currency))
        
        # Show data
        data = {
            "Account": ["Purchases", "Sales"],
            "Debit": [format_currency(conv_debits, st.session_state.currency), "0.00 " + st.session_state.currency],
            "Credit": ["0.00 " + st.session_state.currency, format_currency(conv_credits, st.session_state.currency)]
        }
        df_tb = pd.DataFrame(data)
        st.dataframe(df_tb, use_container_width=True, hide_index=True)
    
    elif st.session_state.selected_menu == "profit_loss":
        st.markdown("### 💹 Profit & Loss Statement")
        
        total_sales = sum(s.get("total", 0) for s in user_data.get("sales", []))
        total_purchases = sum(p.get("total", 0) for p in user_data.get("purchases", []))
        profit = total_sales - total_purchases
        
        # Convert to selected currency
        conv_sales = convert_currency(total_sales, "PKR", st.session_state.currency)
        conv_purchases = convert_currency(total_purchases, "PKR", st.session_state.currency)
        conv_profit = convert_currency(profit, "PKR", st.session_state.currency)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("💰 Total Sales", format_currency(conv_sales, st.session_state.currency))
        with col2:
            st.metric("🛒 Total Purchases", format_currency(conv_purchases, st.session_state.currency))
        with col3:
            st.metric("💹 Profit/Loss", format_currency(conv_profit, st.session_state.currency))
        
        # Detailed view
        st.markdown("---")
        st.markdown("### 📊 Profit & Loss Breakdown")
        
        data = {
            "Item": ["Sales Revenue", "Purchase Costs", "Gross Profit"],
            "Amount": [format_currency(conv_sales, st.session_state.currency), 
                      format_currency(conv_purchases, st.session_state.currency),
                      format_currency(conv_profit, st.session_state.currency)]
        }
        df_pl = pd.DataFrame(data)
        st.dataframe(df_pl, use_container_width=True, hide_index=True)
    
    elif st.session_state.selected_menu == "balance_sheet":
        st.markdown("### 📋 Balance Sheet")
        
        total_sales = sum(s.get("total", 0) for s in user_data.get("sales", []))
        total_purchases = sum(p.get("total", 0) for p in user_data.get("purchases", []))
        raw_materials_value = sum(rm.get("total_value", 0) for rm in user_data.get("raw_materials", []))
        finished_goods_value = sum(fg.get("total_value", 0) for fg in user_data.get("finished_goods", []))
        
        # Convert to selected currency
        conv_sales = convert_currency(total_sales, "PKR", st.session_state.currency)
        conv_purchases = convert_currency(total_purchases, "PKR", st.session_state.currency)
        conv_rm = convert_currency(raw_materials_value, "PKR", st.session_state.currency)
        conv_fg = convert_currency(finished_goods_value, "PKR", st.session_state.currency)
        
        total_assets = conv_rm + conv_fg
        total_liabilities = conv_purchases
        total_equity = total_assets - total_liabilities
        
        st.markdown("#### 📊 Assets")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("🌾 Raw Materials", format_currency(conv_rm, st.session_state.currency))
        with col2:
            st.metric("📦 Finished Goods", format_currency(conv_fg, st.session_state.currency))
        with col3:
            st.metric("💰 Total Assets", format_currency(total_assets, st.session_state.currency))
        
        st.markdown("---")
        st.markdown("#### 📈 Liabilities & Equity")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("🛒 Liabilities (Purchases)", format_currency(total_liabilities, st.session_state.currency))
        with col2:
            st.metric("📊 Equity", format_currency(total_equity, st.session_state.currency))
        with col3:
            st.metric("✅ Total L+E", format_currency(total_liabilities + total_equity, st.session_state.currency))
    
    elif st.session_state.selected_menu == "inventory_closing":
        st.markdown("### 📊 Inventory Closing Report")
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### Raw Materials Closing Stock")
            rm = user_data.get("raw_materials", [])
            if rm:
                df_rm = pd.DataFrame(rm)
                st.metric("Total Value", f"₹{df_rm['total_value'].sum():,.2f}")
                st.dataframe(df_rm[["name", "quantity", "unit", "total_value"]], use_container_width=True, hide_index=True)
            else:
                st.info("No raw materials")
        
        with col2:
            st.markdown("#### Finished Goods Closing Stock")
            fg = user_data.get("finished_goods", [])
            if fg:
                df_fg = pd.DataFrame(fg)
                st.metric("Total Value", f"₹{df_fg['total_value'].sum():,.2f}")
                st.dataframe(df_fg[["name", "quantity", "unit", "total_value"]], use_container_width=True, hide_index=True)
            else:
                st.info("No finished goods")
    
    elif st.session_state.selected_menu == "aging_reports":
        st.markdown("### ⏳ Aging Reports")
        
        # Calculate aging of sales
        sales = user_data.get("sales", [])
        if sales:
            today = datetime.now()
            aging_data = []
            
            for sale in sales:
                sale_date = datetime.strptime(sale.get("date", "").split(" ")[0], "%Y-%m-%d")
                days_old = (today - sale_date).days
                
                if days_old <= 30:
                    bucket = "0-30 Days"
                elif days_old <= 60:
                    bucket = "31-60 Days"
                elif days_old <= 90:
                    bucket = "61-90 Days"
                else:
                    bucket = "90+ Days"
                
                aging_data.append({
                    "Customer": sale.get("customer", ""),
                    "Amount": sale.get("total", 0),
                    "Days Old": days_old,
                    "Bucket": bucket
                })
            
            df_aging = pd.DataFrame(aging_data)
            st.dataframe(df_aging, use_container_width=True, hide_index=True)
            
            # Summary by bucket
            summary = df_aging.groupby("Bucket")["Amount"].sum()
            st.markdown("#### Summary by Age Bucket")
            st.bar_chart(summary)
        else:
            st.info("No sales to age.")
    
    # ========================
    # SETTINGS
    # ========================
    
    elif st.session_state.selected_menu == "last_login":
        st.markdown("### 👤 Last Login Information")
        last_login = user_data.get("last_login", "Never")
        st.metric("Last Login", last_login)
        st.info("Your account information is secure and stored locally.")
    
    elif st.session_state.selected_menu == "change_pwd":
        st.markdown("### 🔐 Change Password")
        with st.form("pwd_form"):
            old_pwd = st.text_input("Current Password", type="password")
            new_pwd = st.text_input("New Password", type="password")
            confirm_pwd = st.text_input("Confirm Password", type="password")
            
            if st.form_submit_button("✅ Change Password"):
                users = load_all_users()
                for user in users:
                    if user["username"] == st.session_state.user and user["password"] == old_pwd:
                        if new_pwd == confirm_pwd and len(new_pwd) >= 4:
                            user["password"] = new_pwd
                            save_all_users(users)
                            st.success("✅ Password changed successfully!")
                        else:
                            st.error("❌ Passwords do not match or too short!")
                        break
                else:
                    st.error("❌ Current password is incorrect!")
