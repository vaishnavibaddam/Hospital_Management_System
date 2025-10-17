import streamlit as st
import mysql.connector
import pandas as pd
from datetime import date
import hashlib
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# ------------------------------
# MySQL Connection
# ------------------------------
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",        # your MySQL username
        password="tiger",  # your MySQL password
        database="hospital_db"
    )

# ------------------------------
# Helper Functions
# ------------------------------
def execute_query(query, values=None):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(query, values or ())
    conn.commit()
    conn.close()

def fetch_data(query):
    conn = get_connection()
    df = pd.read_sql(query, conn)
    conn.close()
    return df

def fetch_user(username):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE username=%s", (username,))
    user = cursor.fetchone()
    conn.close()
    return user

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def send_verification_email(to_email, username, purpose="register"):
    sender_email = "youremail@example.com"        # Replace with your email
    sender_password = "your-email-password"      # Replace with your app password
    message = MIMEMultipart("alternative")
    if purpose=="register":
        subject = "HMS - Verify Your Email"
        text = f"Hi {username},\n\nThank you for registering in the Hospital Management System.\nYour account is now active.\n"
    else:  # forgot password
        subject = "HMS - Password Reset Confirmation"
        text = f"Hi {username},\n\nYour password has been successfully reset in the Hospital Management System.\n"
    message["Subject"] = subject
    message["From"] = sender_email
    message["To"] = to_email
    message.attach(MIMEText(text, "plain"))
    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, to_email, message.as_string())
        server.quit()
        print(f"Email sent to {to_email}")
    except Exception as e:
        print("Error sending email:", e)

# ------------------------------
# Streamlit App
# ------------------------------
st.set_page_config(page_title="🏥 Hospital Management System", layout="wide")
st.title("🏥 Hospital Management System")

# ------------------------------
# Session State
# ------------------------------
if "login" not in st.session_state:
    st.session_state.login = False
    st.session_state.user = None

# ------------------------------
# Tabs: Login / Register / Forgot Password
# ------------------------------
tab1, tab2, tab3 = st.tabs(["Login", "Register", "Forgot Password"])

# --------- Login ---------
with tab1:
    st.subheader("Login")
    username = st.text_input("Username", key="login_user")
    password = st.text_input("Password", type="password", key="login_pass")
    if st.button("Login"):
        user = fetch_user(username)
        if user and user['password'] == hash_password(password):
            st.session_state.login = True
            st.session_state.user = user
            st.success(f"Welcome {user['username']} ({user['role']})!")
            st.experimental_rerun()
        else:
            st.error("❌ Invalid username or password")

# --------- Register ---------
# --------- Register ---------
with tab2:
    st.subheader("Register")
    new_username = st.text_input("Username", key="reg_user")
    email = st.text_input("Email", key="reg_email")
    new_password = st.text_input("Password", type="password", key="reg_pass")
    confirm_password = st.text_input("Confirm Password", type="password", key="reg_pass2")
    role = st.selectbox("Role", ["admin", "doctor", "receptionist"])
    
    if st.button("Register"):
        # ✅ Validation
        if not email:
            st.error("❌ Please enter your email")
        elif "@" not in email or "." not in email:
            st.error("❌ Please enter a valid email address")
        elif new_password != confirm_password:
            st.error("❌ Passwords do not match")
        elif fetch_user(new_username):
            st.error("❌ Username already exists")
        else:
            # ✅ Save user with email
            execute_query(
                "INSERT INTO users (username, email, password, role) VALUES (%s,%s,%s,%s)",
                (new_username, email, hash_password(new_password), role)
            )
            # ✅ Send confirmation email
            send_verification_email(email, new_username, "register")
            st.success("✅ Registration successful! A verification email has been sent.")


# --------- Forgot Password ---------
with tab3:
    st.subheader("Forgot Password")
    forgot_username = st.text_input("Enter your username", key="forgot_user")
    new_pass = st.text_input("New Password", type="password", key="forgot_new_pass")
    confirm_pass = st.text_input("Confirm New Password", type="password", key="forgot_confirm_pass")
    
    if st.button("Reset Password"):
        user = fetch_user(forgot_username)
        if not user:
            st.error("❌ Username not found")
        elif new_pass != confirm_pass:
            st.error("❌ Passwords do not match")
        else:
            execute_query("UPDATE users SET password=%s WHERE username=%s",
                          (hash_password(new_pass), forgot_username))
            send_verification_email(user['email'], forgot_username, "forgot")
            st.success("✅ Password reset successfully! A confirmation email has been sent.")

# ------------------------------
# Role-based Menu
# -----------------------------
if st.session_state.login and st.session_state.user is not None:
    user_role = st.session_state.user['role']
    
    menu = []
    if user_role == "admin":
        menu = ["Home", "Doctors", "Patients", "Appointments", "Bills", "Reports"]
    elif user_role == "receptionist":
        menu = ["Home", "Patients", "Appointments", "Bills"]
    elif user_role == "doctor":
        menu = ["Home", "Appointments", "Reports"]

    choice = st.sidebar.selectbox("Menu", menu)
    
    if st.sidebar.button("Logout"):
        st.session_state.login = False
        st.session_state.user = None
        st.experimental_rerun()
else:
    st.warning("❌ Please login to access the system")
    st.stop()

