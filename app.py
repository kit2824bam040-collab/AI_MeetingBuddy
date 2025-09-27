



import plotly.express as px
from datetime import datetime
import streamlit as st




# ----- Style for dashboard and common UI -----
def style_dashboard():
    st.markdown("""
    <style>
    .dashboard-container {
        background: linear-gradient(120deg, #667eea 0%, #764ba2 100%);
        border-radius: 18px;
        padding: 2rem;
        box-shadow: 0 4px 32px rgba(102, 126, 234, 0.18);
        color: white;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    .dashboard-header {
        font-size: 2.8rem;
        font-weight: 700;
        margin-bottom: 1rem;
        text-shadow: 0 2px 12px rgba(0,0,0,0.3);
    }
    .metric-card {
        background: white;
        color: #333;
        border-radius: 16px;
        box-shadow: 0 2px 12px rgba(102, 126, 234, 0.1);
        padding: 1.5rem 2rem;
        text-align: center;
        font-weight: 600;
        transition: box-shadow 0.25s ease;
        margin-bottom: 1rem;
    }
    .metric-card:hover {
        box-shadow: 0 4px 24px rgba(102, 126, 234, 0.2);
    }
    .metric-value {
        font-size: 2.5rem;
        margin-top: 0.4rem;
        color: #667eea;
    }
    .primary-btn {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white !important;
        border: none;
        border-radius: 12px;
        padding: 1rem 2rem;
        font-size: 1.2rem;
        font-weight: 700;
        box-shadow: 0 4px 16px rgba(102, 126, 234, 0.2);
        transition: background 0.3s ease;
        cursor: pointer;
        display: inline-block;
        margin: 1rem 0;
    }
    .primary-btn:hover {
        background: linear-gradient(90deg, #5a6bcd 0%, #6b3ea2 100%);
    }
    .card-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit,minmax(280px,1fr));
        gap: 24px;
        margin-top: 1rem;
    }
    </style>
    """, unsafe_allow_html=True)

def render_metrics():
    metrics = {
        "Total Meetings": 34,
        "Trust Score": 87.3,
        "Pending Actions": 5,
        "Current Time": datetime.now().strftime("%H:%M %Z")
    }
    cols = st.columns(len(metrics))
    for i, (title, value) in enumerate(metrics.items()):
        cols[i].markdown(f'''
        <div class="metric-card">
            <div>{title}</div>
            <div class="metric-value">{value}</div>
        </div>
        ''', unsafe_allow_html=True)

def render_reminders():
    st.subheader("Reminders")
    if 'reminders' not in st.session_state:
        st.session_state.reminders = [
            {"text": "Prepare Q4 sales report", "completed": False},
            {"text": "Follow up with distributor", "completed": False},
            {"text": "Schedule product demo for clients", "completed": False}
        ]
    for i, r in enumerate(st.session_state.reminders):
        col1, col2 = st.columns([8, 1])
        with col1:
            st.markdown(f"{'✅' if r['completed'] else '🔔'} {r['text']}")
        with col2:
            if not r['completed']:
                unique_key = f"rem_done_{i}_{r['text'][:20].replace(' ', '_')}"
                if st.button(f"Mark Done {i}", key=unique_key):
                    st.session_state.reminders[i]['completed'] = True
                    st.success("Marked as completed!")
    new_rem = st.text_input("Add new reminder", key="new_reminder")
    if st.button("Add Reminder", key="add_reminder_btn") and new_rem.strip():
        st.session_state.reminders.append({"text": new_rem.strip(), "completed": False})
        st.success("Reminder added!")

def render_upcoming_meetings():
    st.subheader("Upcoming Meetings")
    if 'meetings' not in st.session_state:
        st.session_state.meetings = [
            {"topic": "Sales Review", "time": "2025-09-28 10:00 AM"},
            {"topic": "Product Update", "time": "2025-09-29 02:00 PM"},
            {"topic": "Strategy Meeting", "time": "2025-10-01 11:00 AM"}
        ]
    for i, mtg in enumerate(st.session_state.meetings):
        col1, col2 = st.columns([8, 1])
        with col1:
            st.markdown(f"**{mtg['topic']}** at {mtg['time']}")
        with col2:
            if st.button(f"Delete {i}", key=f"del_meeting_{i}"):
                st.session_state.meetings.pop(i)
                st.success("Meeting deleted!")
                st.experimental_rerun()
    st.markdown("---")
    new_topic = st.text_input("Meeting Topic", key="new_meeting_topic")
    new_time = st.text_input("Meeting Time", key="new_meeting_time")
    if st.button("Add Meeting", key="add_meeting_btn"):
        if new_topic.strip() and new_time.strip():
            st.session_state.meetings.append({"topic": new_topic.strip(), "time": new_time.strip()})
            st.success("Meeting added!")
import sqlite3
import requests
import streamlit_authenticator as stauth
import streamlit as st

# ----- Dashboard render functions -----
def render_header():
    st.markdown('<div class="dashboard-header">AI Meeting Buddy Dashboard</div>', unsafe_allow_html=True)

    st.markdown("""
    <style>
    /* Dashboard container with gradient background */
    .dashboard-container {
        background: linear-gradient(120deg, #667eea 0%, #764ba2 100%);
        border-radius: 18px;
        padding: 2rem;
        box-shadow: 0 4px 32px rgba(102, 126, 234, 0.18);
        color: white;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    .dashboard-header {
        font-size: 2.8rem;
        font-weight: 700;
        margin-bottom: 1rem;
        text-shadow: 0 2px 12px rgba(0,0,0,0.3);
    }
    .metric-card {
        background: white;
        color: #333;
        border-radius: 16px;
        box-shadow: 0 2px 12px rgba(102, 126, 234, 0.1);
        padding: 1.5rem 2rem;
        text-align: center;
        font-weight: 600;
        transition: box-shadow 0.25s ease;
        margin-bottom: 1rem;
    }
    .metric-card:hover {
        box-shadow: 0 4px 24px rgba(102, 126, 234, 0.2);
    }
    .metric-value {
        font-size: 2.5rem;
        margin-top: 0.4rem;
        color: #667eea;
    }
    .primary-btn {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white !important;
        border: none;
        border-radius: 12px;
        padding: 1rem 2rem;
        font-size: 1.2rem;
        font-weight: 700;
        box-shadow: 0 4px 16px rgba(102, 126, 234, 0.2);
        transition: background 0.3s ease;
        cursor: pointer;
        display: inline-block;
        margin: 1rem 0;
    }
    .primary-btn:hover {
        background: linear-gradient(90deg, #5a6bcd 0%, #6b3ea2 100%);
    }
    .card-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit,minmax(280px,1fr));
        gap: 24px;
        margin-top: 1rem;
    }
    </style>
    """, unsafe_allow_html=True)
    # Remove duplicate block, already handled above

def render_analytics(chart_key):
    st.subheader("Analytics Overview")
    if 'analytics_data' not in st.session_state:
        st.session_state.analytics_data = {
            "Product": ["Zoho CRM", "Zoho Books", "Zoho Desk"],
            "Revenue": [15000, 12000, 9000]
        }
    prod_col, rev_col = st.columns(2)
    with prod_col:
        new_prod = st.text_input("Add Product", key=f"new_prod_{chart_key}")
    with rev_col:
        new_rev = st.number_input("Add Revenue", min_value=0, key=f"new_rev_{chart_key}")
    if st.button("Add Analytics Entry", key=f"add_analytics_{chart_key}") and new_prod.strip():
        st.session_state.analytics_data["Product"].append(new_prod.strip())
        st.session_state.analytics_data["Revenue"].append(new_rev)
        st.success("Analytics entry added!")
    fig = px.bar(st.session_state.analytics_data, x="Product", y="Revenue", color="Product", title="Revenue by Product")
    st.plotly_chart(fig, use_container_width=True, key=chart_key)

def dashboard_page():
    style_dashboard()
    st.markdown('<div class="dashboard-container">', unsafe_allow_html=True)

    render_header()
    render_metrics()

    st.markdown('<div class="card-grid">', unsafe_allow_html=True)
    with st.container():
        render_reminders()
    with st.container():
        render_upcoming_meetings()
    with st.container():
        render_analytics(chart_key="dashboard_analytics_chart_main")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)



# ----- SQLite user database setup -----
DB_PATH = "users.db"
def init_user_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()
init_user_db()

def register_user_db(username, password):
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False

def authenticate_user_db(username, password):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT password FROM users WHERE username = ?", (username,))
    row = c.fetchone()
    conn.close()
    return row is not None and row[0] == password

# ----- Login page -----
def loginpage():
        st.title("AI Meeting Buddy Login")
        st.write("Use Google sign-in below.")
        # Example config for streamlit-authenticator
        import yaml
        from yaml import SafeLoader
        config = yaml.load('''
        credentials:
            usernames:
                user1:
                    email: user1@gmail.com
                    name: User One
        cookie:
            expiry_days: 1
            key: some_signature_key
            name: some_cookie_name
        preauthorized:
            emails:
                - user1@gmail.com
        providers:
            google:
                client_id: "YOUR_GOOGLE_CLIENT_ID"
                client_secret: "YOUR_GOOGLE_CLIENT_SECRET"
                redirect_uri: "YOUR_REDIRECT_URI"
        ''', SafeLoader)
        authenticator = stauth.Authenticate(config['credentials'], config['cookie']['name'], config['cookie']['key'], config['cookie']['expiry_days'], config['preauthorized'], config['providers'])
        name, authentication_status, username = authenticator.login('Login', 'main')
        if authentication_status:
                st.session_state.loggedin = True
                st.session_state.username = username
                st.success(f"Welcome, {name}!")
        elif authentication_status is False:
                st.error('Username/password is incorrect or Google sign-in failed')
        elif authentication_status is None:
                st.warning('Please enter your credentials or sign in with Google')

# ----- Signup page -----
def signuppage():
    st.title("AI Meeting Buddy Signup")
    st.info("Sign up is managed via Google sign-in or admin registration. Contact admin to add your account, or use Google sign-in.")


# ----- Main Application -----
def main():
    st.set_page_config(page_title="AI Meeting Buddy", layout="wide")

    # Initialize session state
    if 'loggedin' not in st.session_state:
        st.session_state.loggedin = False
    if 'username' not in st.session_state:
        st.session_state.username = ""


    # Show login/signup tabs if not logged in
    if not st.session_state.loggedin:
        tab = st.radio("Select page:", ["Login", "Sign Up"], index=0)
        if tab == "Login":
            loginpage()
        else:
            signuppage()
        return

    # After login, show dashboard as landing page
    dashboard_page()

    # Sidebar navigation (optional)
    with st.sidebar:
        selectedtab = st.radio("Navigate to:", ["Dashboard", "Smart Scheduling", "Agenda Generator", "Voice Assistant"], index=0)

    if selectedtab == "Dashboard":
        dashboard_page()
    elif selectedtab == "Smart Scheduling":
        st.header("Smart Scheduling")
        st.markdown("""
        **AI Smart Scheduler:**
        - Next optimal meeting slot: <span style='color:#667eea;font-weight:600;'>2025-09-30 10:00 AM</span> (all participants available)
        - AI recommends scheduling with Zoho Chennai and Distributor Germany for best timezone overlap.
        - No conflicts detected for the next week.
        """, unsafe_allow_html=True)
        render_analytics(chart_key="dashboard_analytics_chart_scheduling")
    elif selectedtab == "Agenda Generator":
        st.header("Agenda Generator")
        st.markdown("""
        **AI Agenda Generator:**
        - Key topics: Review Q4 sales, Discuss distributor feedback, Plan product demo.
        - Action items: Prepare Q4 report, Follow up with distributor, Schedule demo.
        """, unsafe_allow_html=True)

