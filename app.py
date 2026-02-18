"""
GDPR-Compliant Hospital Management Dashboard
Dark Theme - Professional Medical Interface
Implements CIA Triad with Streamlit
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import plotly.graph_objects as go
import plotly.express as px
from database import HospitalDatabase
from auth import authenticate_user
from encryption import anonymize_patient, should_show_raw_data, should_show_data, anonymize_name, anonymize_contact

# Page config
st.set_page_config(
    page_title="MediCare Hospital System",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Modern Dark Hospital Theme CSS
st.markdown("""
<style>
    /* Main Dark Theme */
    .main {
        background: linear-gradient(135deg, #0a0e27 0%, #1a1f3a 100%);
        color: #e8eaf6;
    }

    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1f3a 0%, #0f1419 100%);
        border-right: 1px solid #2d3748;
    }

    [data-testid="stSidebar"] .css-17eq0hr {
        color: #e8eaf6;
    }

    /* Header Styling */
    .hospital-header {
        background: linear-gradient(135deg, #1e3a8a 0%, #3730a3 50%, #1e40af 100%);
        padding: 30px;
        border-radius: 15px;
        text-align: center;
        margin-bottom: 30px;
        box-shadow: 0 8px 32px rgba(59, 130, 246, 0.3);
        border: 1px solid rgba(59, 130, 246, 0.2);
    }

    .hospital-header h1 {
        color: #ffffff;
        font-size: 2.5em;
        margin: 0;
        font-weight: 700;
        text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3);
    }

    .hospital-header p {
        color: #bfdbfe;
        margin: 10px 0 0 0;
        font-size: 1.1em;
    }

    .hospital-header small {
        color: #93c5fd;
        font-size: 0.9em;
    }

    /* Login Box */
    # .login-container {
    #     background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
    #     padding: 40px;
    #     border-radius: 20px;
    #     box-shadow: 0 10px 40px rgba(0, 0, 0, 0.5);
    #     border: 1px solid #334155;
    # }

    /* Cards & Metrics */
    .metric-card {
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        padding: 20px;
        border-radius: 15px;
        border: 1px solid #334155;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
    }

    /* Buttons */
    .stButton>button {
        background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 12px 28px;
        font-weight: 600;
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.4);
        transition: all 0.3s ease;
    }

    .stButton>button:hover {
        background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%);
        box-shadow: 0 6px 16px rgba(59, 130, 246, 0.6);
        transform: translateY(-2px);
    }

    /* Tables */
    .dataframe {
        background: #1e293b !important;
        color: #e8eaf6 !important;
        border: 1px solid #334155 !important;
        border-radius: 10px !important;
    }

    .dataframe thead tr th {
        background: linear-gradient(135deg, #1e40af 0%, #1e3a8a 100%) !important;
        color: white !important;
        font-weight: 600 !important;
        padding: 12px !important;
    }

    .dataframe tbody tr {
        background: #1e293b !important;
        color: #e8eaf6 !important;
        border-bottom: 1px solid #334155 !important;
    }

    .dataframe tbody tr:hover {
        background: #2d3748 !important;
    }

    /* Success/Error Messages */
    .stSuccess {
        background: linear-gradient(135deg, #065f46 0%, #047857 100%);
        color: #d1fae5;
        border-radius: 10px;
        border-left: 4px solid #10b981;
    }

    .stError {
        background: linear-gradient(135deg, #991b1b 0%, #dc2626 100%);
        color: #fee2e2;
        border-radius: 10px;
        border-left: 4px solid #ef4444;
    }

    .stWarning {
        background: linear-gradient(135deg, #92400e 0%, #d97706 100%);
        color: #fef3c7;
        border-radius: 10px;
        border-left: 4px solid #f59e0b;
    }

    .stInfo {
        background: linear-gradient(135deg, #1e40af 0%, #2563eb 100%);
        color: #dbeafe;
        border-radius: 10px;
        border-left: 4px solid #3b82f6;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] button {
        background: #1e293b;
        color: #94a3b8;
        border-radius: 8px 8px 0 0;
        font-weight: 600;
    }

    .stTabs [data-baseweb="tab-list"] button[aria-selected="true"] {
        background: linear-gradient(135deg, #1e40af 0%, #1e3a8a 100%);
        color: white;
    }

    /* Input Fields */
    .stTextInput>div>div>input,
    .stTextArea>div>div>textarea,
    .stSelectbox>div>div>select {
        background: #1e293b;
        color: #e8eaf6;
        border: 1px solid #334155;
        border-radius: 8px;
    }

    .stTextInput>div>div>input:focus,
    .stTextArea>div>div>textarea:focus {
        border-color: #3b82f6;
        box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.2);
    }

    /* Metric Values */
    [data-testid="stMetricValue"] {
        color: #60a5fa;
        font-size: 2em;
        font-weight: 700;
    }

    /* Radio Buttons */
    .stRadio>div {
        background: #1e293b;
        padding: 15px;
        border-radius: 10px;
        border: 1px solid #334155;
    }

    /* Medical Icons */
    .medical-icon {
        font-size: 2em;
        margin-bottom: 10px;
    }

    /* Footer */
    .footer-container {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        padding: 20px;
        border-radius: 10px;
        margin-top: 30px;
        border: 1px solid #334155;
    }

    /* Scrollbar */
    ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }

    ::-webkit-scrollbar-track {
        background: #0f172a;
    }

    ::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, #1e40af 0%, #3730a3 100%);
        border-radius: 5px;
    }

    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(135deg, #2563eb 0%, #4f46e5 100%);
    }

    /* Chart Background */
    .js-plotly-plot {
        background: #1e293b !important;
        border-radius: 10px;
        padding: 10px;
    }
</style>
""", unsafe_allow_html=True)

# Initialize database
db = HospitalDatabase()

# Initialize session state
if "user_id" not in st.session_state:
    st.session_state.user_id = None
if "username" not in st.session_state:
    st.session_state.username = None
if "user_role" not in st.session_state:
    st.session_state.user_role = None
if "gdpr_consent" not in st.session_state:
    st.session_state.gdpr_consent = False
if "login_time" not in st.session_state:
    st.session_state.login_time = None

                
# Login page
def show_login():
    """Display modern dark-themed login page"""
    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        st.markdown("""
        <div class="hospital-header">
            <div class="medical-icon">🏥</div>
            <h1>MediCare Hospital</h1>
            <p>Advanced Patient Management System</p>
            <small>🔒 Secure • ✅ GDPR Compliant</small>
        </div>
        """, unsafe_allow_html=True)

        # st.markdown('<div class="login-container">', unsafe_allow_html=True)
        st.subheader("Login")

        username = st.text_input("👤 Username", placeholder="Enter your username", key="login_user")
        password = st.text_input("🔑 Password", type="password", placeholder="Enter your password", key="login_pass")

        # GDPR Consent Banner
        if not st.session_state.gdpr_consent:
            st.warning("""
            **🔒 GDPR Compliance Notice**

            This system processes patient data in compliance with GDPR regulations. 
            By continuing, you consent to our privacy policy and data processing practices.
            """)

            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("✓ Accept & Continue", use_container_width=True, type="primary"):
                    st.session_state.gdpr_consent = True
                    st.rerun()
            with col3:
                if st.button("✗ Decline", use_container_width=True):
                    st.error("⚠️ You must accept GDPR compliance to use this system.")
                    # st.stop()
                    
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            if st.button("Sign In", use_container_width=True, type="primary"):
                user = authenticate_user(db, username, password)

                if user and st.session_state.gdpr_consent:
                    st.session_state.user_id = user['user_id']
                    st.session_state.username = user['username']
                    st.session_state.user_role = user['role']
                    st.session_state.login_time = datetime.now()
                    db.add_log(user['user_id'], user['username'], user['role'], 'login', 'User logged in successfully')
                    st.success("✅ Login successful! Redirecting...")
                    st.rerun()
                else:
                    st.error("❌ Invalid credentials. Please try again.")

        with col_btn2:
            if st.button("Need Help ?", use_container_width=True):
                st.info("Contact your system administrator for assistance.")

# Patient List View
def show_patient_list():
    """Display patient list based on role"""
    st.subheader("📋 Patient Records")

    patients = db.get_all_patients()

    if not patients:
        st.info("ℹ️ No patient records found in the database")
        return

    # Convert to DataFrame
    df = pd.DataFrame(patients)

    # Show raw data only for admin
    show_raw = should_show_raw_data(st.session_state.user_role)

    if show_raw:
        col1, col2 = st.columns([3, 1])
        with col1:
            view_option = st.radio("📊 Data View Mode", ["🔓 Raw Data", "🔒 Anonymized Data"], horizontal=True)
        with col2:
            st.metric("Total Patients", len(patients))
        display_raw = (view_option == "🔓 Raw Data")
    else:
        st.metric("Total Patients", len(patients))
        display_raw = False

    if display_raw:
        # Admin viewing raw data
        display_df = df[['patient_id', 'name', 'contact', 'diagnosis', 'date_added']]
        display_df.columns = ['ID', 'Patient Name', 'Contact', 'Diagnosis', 'Date Added']
        st.dataframe(display_df, use_container_width=True, height=400)
        db.add_log(st.session_state.user_id, st.session_state.username, 
                   st.session_state.user_role, 'view_data', 'Viewed raw patient data')
    else:
        # Show anonymized data
        display_df = df[['patient_id', 'anonymized_name', 'anonymized_contact', 'diagnosis', 'date_added']]
        display_df.columns = ['ID', 'Patient Code', 'Protected Contact', 'Diagnosis', 'Registration Date']
        st.dataframe(display_df, use_container_width=True, height=400)
        db.add_log(st.session_state.user_id, st.session_state.username, 
                   st.session_state.user_role, 'view_data', 'Viewed anonymized patient data')

# Add/Edit Patient
def show_add_patient():
    """Display add patient form"""
    if st.session_state.user_role not in ['admin', 'receptionist']:
        st.error("⛔ Access Denied: You do not have permission to add patients")
        return

    st.subheader("➕ Register New Patient")

    with st.form("add_patient_form"):
        col1, col2 = st.columns(2)

        with col1:
            name = st.text_input("👤 Patient Full Name", placeholder="e.g., John Smith")
            diagnosis = st.text_area("🩺 Medical Diagnosis", placeholder="Enter diagnosis details", height=100)

        with col2:
            contact = st.text_input("📞 Contact Number", placeholder="e.g., 555-1234")
            st.markdown("**ℹ️ Data Protection Notice:**")
            st.info("Patient data will be automatically anonymized for privacy protection")

        submitted = st.form_submit_button("✓ Register Patient", use_container_width=True, type="primary")

        if submitted:
            if not name or not contact or not diagnosis:
                st.error("❌ All fields are required. Please fill in all information.")
            else:
                # Create anonymized versions
                anon_name = f"ANON_[ID]"
                anon_contact = anonymize_contact(contact)

                patient_id = db.add_patient(name, contact, diagnosis, anon_name, anon_contact)

                if patient_id:
                    # Update with actual patient ID
                    conn = db.get_connection()
                    cursor = conn.cursor()
                    cursor.execute(
                        "UPDATE patients SET anonymized_name = ? WHERE patient_id = ?",
                        (f"ANON_{patient_id}", patient_id)
                    )
                    conn.commit()
                    conn.close()

                    st.success(f"✅ Patient registered successfully! **Reference ID: {patient_id}**")
                    db.add_log(st.session_state.user_id, st.session_state.username, 
                              st.session_state.user_role, 'add_patient', f'Registered patient: {name} (ID: {patient_id})')
                else:
                    st.error("❌ Error registering patient. Please try again.")

# Audit Logs (Admin Only)
def show_audit_logs():
    """Display audit logs for admin"""
    if st.session_state.user_role != 'admin':
        st.error("⛔ Access Denied: Administrator privileges required")
        return

    st.subheader("📊 System Audit Trail")

    # Filter options
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        all_users = list(set([log['username'] for log in db.get_all_logs()]))
        filter_user = st.selectbox("👤 Filter by User", ["All Users"] + all_users)

    with col2:
        filter_action = st.selectbox("⚡ Filter by Action", ["All Actions", "login", "logout", "view_data", "add_patient", "anonymize", "export_csv"])

    with col3:
        days_back = st.number_input("📅 Days Back", min_value=1, max_value=365, value=30)

    with col4:
        total_logs = len(db.get_all_logs())
        st.metric("Total Logs", total_logs)

    # Get logs
    all_logs = db.get_all_logs()

    # Apply filters
    filtered_logs = all_logs

    if filter_user != "All Users":
        filtered_logs = [log for log in filtered_logs if log['username'] == filter_user]

    if filter_action != "All Actions":
        filtered_logs = [log for log in filtered_logs if log['action'] == filter_action]

    cutoff_date = datetime.now() - timedelta(days=days_back)
    filtered_logs = [log for log in filtered_logs 
                     if datetime.fromisoformat(log['timestamp']) > cutoff_date]

    if filtered_logs:
        df = pd.DataFrame(filtered_logs)
        df['timestamp'] = pd.to_datetime(df['timestamp']).dt.strftime('%Y-%m-%d %H:%M:%S')
        st.dataframe(df[['log_id', 'username', 'role', 'action', 'details', 'timestamp']], 
                     use_container_width=True, height=400)

        st.success(f"Showing **{len(filtered_logs)}** log entries")

        db.add_log(st.session_state.user_id, st.session_state.username, 
                  st.session_state.user_role, 'view_audit_logs', f'Viewed {len(filtered_logs)} audit log entries')
    else:
        st.info("ℹNo logs found matching the selected filters")

# Activity Graphs (Admin & Doctor)
def show_activity_graphs():
    """Display activity graphs"""
    if st.session_state.user_role not in ['admin', 'doctor']:
        st.error("⛔ Access Denied: Insufficient privileges")
        return

    st.subheader("📈 System Activity Analytics")

    summary = db.get_action_summary()

    # Color scheme for dark theme
    colors_gradient = ['#3b82f6', '#2563eb', '#1d4ed8', '#1e40af', '#1e3a8a']

    if summary['daily_actions']:
        # Daily actions chart
        daily_df = pd.DataFrame(summary['daily_actions'])
        fig1 = go.Figure()
        fig1.add_trace(go.Scatter(
            x=daily_df['date'], 
            y=daily_df['count'],
            mode='lines+markers',
            line=dict(color='#3b82f6', width=3),
            marker=dict(size=8, color='#60a5fa'),
            fill='tozeroy',
            fillcolor='rgba(59, 130, 246, 0.2)'
        ))
        fig1.update_layout(
            title='User Actions Per Day (Last 30 Days)',
            xaxis_title='Date',
            yaxis_title='Number of Actions',
            plot_bgcolor='#1e293b',
            paper_bgcolor='#1e293b',
            font=dict(color='#e8eaf6'),
            hovermode='x unified',
            height = 400
        )
        st.plotly_chart(fig1, use_container_width=True)

    if summary['action_types'] and summary['actions_by_role']:
        col1, gap, col2 = st.columns([2,0.1,2])

        with col1:
            # Action type distribution
            action_df = pd.DataFrame(summary['action_types'])
            fig2 = px.bar(
                action_df, 
                x='action', 
                y='count',
                title='Actions by Type',
                labels={'action': 'Action Type', 'count': 'Count'},
                color='count',
                color_continuous_scale='Blues'
            )
            fig2.update_layout(
                plot_bgcolor='#1e293b',
                paper_bgcolor='#1e293b',
                font=dict(color='#e8eaf6'),
                height = 400
            )
            st.plotly_chart(fig2, use_container_width=True)

        with gap:
            pass
        
        with col2:
            # Pie chart for role distribution
            role_df = pd.DataFrame(summary['actions_by_role'])
            fig3 = px.pie(
                role_df, 
                values='count', 
                names='role',
                title='Actions by User Role',
                color_discrete_sequence=colors_gradient
            )
            fig3.update_layout(
                plot_bgcolor='#1e293b',
                paper_bgcolor='#1e293b',
                font=dict(color='#e8eaf6'),
                height = 400
            )
            st.plotly_chart(fig3, use_container_width=True)

    db.add_log(st.session_state.user_id, st.session_state.username, 
              st.session_state.user_role, 'view_graphs', 'Viewed activity analytics graphs')

# GDPR Settings (Admin Only)
def show_gdpr_settings():
    """Display GDPR settings"""
    if st.session_state.user_role != 'admin':
        st.error("⛔ Access Denied: Administrator privileges required")
        return

    st.subheader("⚙️ GDPR Compliance Settings")

    settings = db.get_gdpr_settings()
    current_retention = settings.get('retention_days', 90)

    # Data Retention Timer
    st.markdown("### 📅 Data Retention Policy")

    col1, col2 = st.columns([2, 1])
    with col1:
        new_retention = st.number_input(
            "Retention Period (days)", 
            min_value=1, 
            max_value=3650, 
            value=current_retention,
            help="Set how long patient data should be retained before auto-deletion"
        )
    with col2:
        if st.button("💾 Update Policy", type="primary"):
            db.update_retention_days(new_retention)
            st.success(f"✅ Retention period updated to **{new_retention} days**")
            db.add_log(st.session_state.user_id, st.session_state.username, 
                      st.session_state.user_role, 'update_gdpr_settings', 
                      f'Updated retention period to {new_retention} days')

    # Show oldest records
    st.markdown("### 🗂️ Data Deletion Timeline")
    patients = db.get_all_patients()
    if patients:
        oldest = min(patients, key=lambda x: x['date_added'])
        oldest_date = datetime.fromisoformat(oldest['date_added'])
        deletion_date = oldest_date + timedelta(days=new_retention)
        days_until_deletion = (deletion_date - datetime.now()).days

        col1, col2, col3 = st.columns(3)
        col1.metric("📊 Oldest Record", oldest_date.strftime("%Y-%m-%d"))
        col2.metric("🗑️ Deletion Date", deletion_date.strftime("%Y-%m-%d"))
        col3.metric("⏳ Days Remaining", max(0, days_until_deletion))

    st.markdown("---")

    # Manual Anonymization
    st.markdown("### 🔐 Data Anonymization Controls")

    col1, col2 = st.columns([2, 1])
    with col1:
        st.info("Re-anonymize all patient records to refresh privacy protection")
    with col2:
        if st.button("🔄 Re-anonymize All", type="secondary", use_container_width=True):
            success = db.anonymize_all_patients()
            if success:
                st.success("✅ All patient records have been re-anonymized")
                db.add_log(st.session_state.user_id, st.session_state.username, 
                          st.session_state.user_role, 'anonymize', 'Re-anonymized all patient records')
            else:
                st.error("❌ Error during anonymization process")

    st.markdown("---")

    # CSV Export
    st.markdown("### 📥 Data Export")

    col1, col2 = st.columns([2, 1])
    with col1:
        st.info("Export anonymized patient data in CSV format for backup or analysis")
    with col2:
        if st.button("📊 Export CSV", type="secondary", use_container_width=True):
            patients = db.get_all_patients()
            if patients:
                export_df = pd.DataFrame([
                    {
                        'Patient_ID': p['patient_id'],
                        'Anonymized_Name': p['anonymized_name'],
                        'Anonymized_Contact': p['anonymized_contact'],
                        'Diagnosis': p['diagnosis'],
                        'Date_Added': p['date_added']
                    }
                    for p in patients
                ])

                csv = export_df.to_csv(index=False)
                st.download_button(
                    label="⬇️ Download CSV File",
                    data=csv,
                    file_name=f"patient_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv",
                    type="primary"
                )

                db.add_log(st.session_state.user_id, st.session_state.username, 
                          st.session_state.user_role, 'export_csv', 'Exported anonymized patient data to CSV')

# System Status Footer
def show_system_status():
    """Display system status in footer"""
    if st.session_state.login_time:
        uptime = (datetime.now() - st.session_state.login_time).total_seconds()
        uptime_str = f"{int(uptime // 3600)}h {int((uptime % 3600) // 60)}m {int(uptime % 60)}s"
    else:
        uptime_str = "N/A"

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("⏱️ Session Duration", uptime_str)
    col2.metric("👤 Current User", st.session_state.username or "N/A")
    col3.metric("🎭 User Role", st.session_state.user_role.title() if st.session_state.user_role else "N/A")
    col4.metric("🕐 Last Sync", datetime.now().strftime("%H:%M:%S"))

# Main app logic
def main():
    # Show login if not authenticated
    if not st.session_state.user_id:
        show_login()
        return

    # Show GDPR consent
    # show_gdpr_consent()

    # Header
    st.markdown(f"""
    <div class="hospital-header">
        <h1>🏥 MediCare Hospital System</h1>
        <p>Welcome back, <strong>{st.session_state.username}</strong>! • Role: <strong>{st.session_state.user_role.title()}</strong></p>
        <small>🔒 Secure Session Active • GDPR Compliant</small>
    </div>
    """, unsafe_allow_html=True)

    # Sidebar
    with st.sidebar:
        st.markdown("Menu")
        st.divider()

        # Role info card
        st.markdown(f"""
        <div class="metric-card">
            <p style="margin: 0; color: #94a3b8;">Logged in as</p>
            <h3 style="margin: 5px 0; color: #60a5fa;">{st.session_state.username}</h3>
            <p style="margin: 0; color: #cbd5e1;">Role: {st.session_state.user_role.title()}</p>
        </div>
        """, unsafe_allow_html=True)
        st.divider()

        # Navigation based on role
        if st.session_state.user_role == 'admin':
            page = st.radio(
                "Select Module", 
                ["🏠 Dashboard", "📋 Patient Records", "➕ Add Patient", "📊 Audit Logs", "⚙️ GDPR Settings", "📈 Analytics"],
                label_visibility="collapsed"
            )
        elif st.session_state.user_role == 'doctor':
            page = st.radio(
                "Select Module", 
                ["🏠 Dashboard", "📋 Patient Records", "📈 Analytics"],
                label_visibility="collapsed"
            )
        else:  # receptionist
            page = st.radio(
                "Select Module", 
                ["🏠 Dashboard", "➕ Register Patient"],
                label_visibility="collapsed"
            )

        st.divider()
        if st.button("🚪 Logout", use_container_width=True, type="secondary"):
            db.add_log(st.session_state.user_id, st.session_state.username, 
                      st.session_state.user_role, 'logout', 'User logged out')
            st.session_state.user_id = None
            st.session_state.username = None
            st.session_state.user_role = None
            st.session_state.gdpr_consent = False
            st.rerun()

    # Page routing
    if page in ["🏠 Dashboard"]:
        st.subheader("📊 System Overview")

        col1, col2, col3, col4 = st.columns(4)

        patients = db.get_all_patients()
        all_logs = db.get_all_logs()
        active_users = len(set([log['username'] for log in all_logs]))

        col1.metric("👥 Total Patients", len(patients))
        col2.metric("📝 System Logs", len(all_logs))
        col3.metric("👤 Active Users", active_users)
        col4.metric("🔐 Security Status", "✅ Secure")
        show_system_status()
        

    elif page in ["📋 Patient Records"]:
        show_patient_list()

    elif page in ["➕ Add Patient", "➕ Register Patient"]:
        show_add_patient()

    elif page in ["📊 Audit Logs"]:
        show_audit_logs()

    elif page in ["⚙️ GDPR Settings"]:
        show_gdpr_settings()

    elif page in ["📈 Analytics"]:
        show_activity_graphs()

if __name__ == "__main__":
    main()
