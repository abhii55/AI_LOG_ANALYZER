import streamlit as st
from llm_engine import explain_threat
import matplotlib.pyplot as plt
import requests
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import tempfile

st.set_page_config(page_title="AI Cybersecurity Analyzer", layout="wide")

# ---------- HEADER ----------
st.markdown("<h1 style='text-align: center;'>🔐 AI Cybersecurity Log Analyzer</h1>", unsafe_allow_html=True)
st.markdown("<hr>", unsafe_allow_html=True)

st.info("👉 Enter details and click 'Analyze Threat' to see results")

# ---------- INPUT ----------
col1, col2 = st.columns(2)

with col1:
    ip = st.text_input("🌐 IP Address", "192.168.1.10")

with col2:
    attempts = st.slider("⚠️ Failed Login Attempts", 1, 20, 5)

analyze = st.button("🚀 Analyze Threat")

uploaded_file = st.file_uploader("📁 Upload Log File (optional)", type=["txt"])

st.markdown("<hr>", unsafe_allow_html=True)

# ---------- MULTI ATTACK DETECTION ----------
def detect_attack_type(log_text):
    log = log_text.lower()

    if "failed password" in log:
        return "Brute Force Attack"
    elif "invalid user" in log:
        return "Unauthorized Access Attempt"
    elif "connection refused" in log:
        return "Network Scanning"
    else:
        return "Suspicious Activity"

# ---------- IP LOCATION ----------
def get_ip_location(ip):
    try:
        res = requests.get(f"http://ip-api.com/json/{ip}").json()
        return f"{res.get('city')}, {res.get('country')}"
    except:
        return "Unknown"

# ---------- PDF GENERATION ----------
def generate_pdf(data):
    file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    doc = SimpleDocTemplate(file.name)
    styles = getSampleStyleSheet()

    content = []
    content.append(Paragraph(f"Attack Type: {data['attack']}", styles["Normal"]))
    content.append(Spacer(1, 10))
    content.append(Paragraph(f"Risk Level: {data['risk']}", styles["Normal"]))
    content.append(Spacer(1, 10))
    content.append(Paragraph(f"Explanation: {data['explanation']}", styles["Normal"]))
    content.append(Spacer(1, 10))

    content.append(Paragraph("Recommended Actions:", styles["Normal"]))
    for act in data["actions"]:
        content.append(Paragraph(f"- {act}", styles["Normal"]))

    doc.build(content)
    return file.name

# ---------- PROCESS ----------
if analyze or uploaded_file:

    log_text = ""

    if uploaded_file:
        log_text = uploaded_file.read().decode("utf-8")

        st.subheader("📄 Log Preview")
        st.text_area("", log_text[:500], height=150)

        attempts = log_text.lower().count("failed")
        ip = "192.168.1.10"
        attack_type = detect_attack_type(log_text)
    else:
        attack_type = "Brute Force Attack"

    threat = {
        "ip": ip,
        "attempts": attempts,
        "type": attack_type
    }

    result = explain_threat(threat)

    # ---------- OUTPUT ----------
    st.subheader("🔍 Threat Analysis")

    if result["risk"] == "High":
        st.markdown(f"<h3 style='color:red;'>🔴 Risk Level: {result['risk']}</h3>", unsafe_allow_html=True)
    elif result["risk"] == "Medium":
        st.markdown(f"<h3 style='color:orange;'>🟡 Risk Level: {result['risk']}</h3>", unsafe_allow_html=True)
    else:
        st.markdown(f"<h3 style='color:green;'>🟢 Risk Level: {result['risk']}</h3>", unsafe_allow_html=True)

    st.markdown(f"### ⚔️ Attack Type: `{result['attack']}`")

    # 🌍 Location
    location = get_ip_location(ip)
    st.markdown(f"### 🌍 IP Location: `{location}`")

    # Explanation
    st.markdown("### 📘 Explanation")
    st.info(result["explanation"])

    # Actions
    st.markdown("### 🛡️ Recommended Actions")
    for action in result["actions"]:
        st.success(f"✔️ {action}")

    # ---------- GRAPH ----------
    st.markdown("### 📊 Attack Trend")

    attempts_data = [1, 2, 3, attempts]

    plt.figure()
    plt.plot(attempts_data, marker='o')

    plt.title("Attack Trend Over Time")
    plt.xlabel("Time (log events)")
    plt.ylabel("Failed Login Attempts")

    st.pyplot(plt)

    # ---------- PDF ----------
    pdf_path = generate_pdf(result)

    with open(pdf_path, "rb") as f:
        st.download_button("📄 Download Report", f, file_name="report.pdf")