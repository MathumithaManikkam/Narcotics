import streamlit as st
import requests
import pandas as pd
import os
from datetime import datetime
import matplotlib.pyplot as plt
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

# -----------------------------
# CONFIG
# -----------------------------
TOR_PROXY = 'socks5h://127.0.0.1:9150'
proxies = {'http': TOR_PROXY, 'https': TOR_PROXY}
DB_FILE = "narcotics_surveillance_log.csv"
PDF_FILE = "investigation_report.pdf"

st.set_page_config(
    page_title="Narcotics Cyber Surveillance Tool",
    page_icon="🕵️",
    layout="wide"
)

st.title("🕵️ Integrated Narcotics Cyber Surveillance Dashboard")
st.markdown("---")


# -----------------------------
# TOR STATUS CHECK
# -----------------------------
def check_tor():
    try:
        requests.get(
            "http://check.torproject.org",
            proxies=proxies,
            timeout=10
        )
        return True
    except:
        return False


tor_status = check_tor()

colA, colB = st.columns([3,1])

with colB:
    if tor_status:
        st.success("🟢 Tor Connected")
    else:
        st.error("🔴 Tor Not Connected")


# -----------------------------
# KEYWORDS DATABASE (AI SIMULATION)
# -----------------------------
KEYWORDS = {
    "Narcotics": [
        "cocaine", "heroin", "mdma", "meth",
        "weed", "lsd", "pills"
    ],
    "Financial Crime": [
        "bitcoin", "wallet", "crypto",
        "escrow", "monero"
    ],
    "Illegal Services": [
        "passport", "counterfeit",
        "weapon", "hack"
    ]
}


# -----------------------------
# PDF GENERATOR
# -----------------------------
def generate_pdf(url, score, findings):

    styles = getSampleStyleSheet()

    doc = SimpleDocTemplate(PDF_FILE)

    elements = []

    elements.append(
        Paragraph("<b>Narcotics Cyber Surveillance Report</b>", styles["Title"])
    )

    elements.append(Spacer(1,10))

    elements.append(
        Paragraph(f"Target URL: {url}", styles["BodyText"])
    )

    elements.append(
        Paragraph(f"Timestamp: {datetime.now()}", styles["BodyText"])
    )

    elements.append(
        Paragraph(f"Risk Score: {score}", styles["BodyText"])
    )

    elements.append(Spacer(1,10))

    elements.append(
        Paragraph("<b>Findings:</b>", styles["Heading3"])
    )

    for f in findings:
        elements.append(
            Paragraph(f, styles["BodyText"])
        )

    doc.build(elements)


# -----------------------------
# INPUT
# -----------------------------
target_url = st.text_input(
    "Enter Onion / Target URL",
    placeholder="http://example.onion"
)


# -----------------------------
# SCAN BUTTON
# -----------------------------
if st.button("🚀 Execute AI Multi-Agent Scan"):

    if not target_url:
        st.warning("Enter target URL")
        st.stop()

    with st.spinner("Agents scanning via TOR..."):

        try:

            response = requests.get(
                target_url,
                proxies=proxies,
                timeout=60
            )

            if response.status_code != 200:

                st.error("Connection failed")
                st.stop()


            content = response.text.lower()
            headers = response.headers


            # -----------------------------
            # AI CLASSIFICATION
            # -----------------------------
            findings = []
            score = 0

            for category, words in KEYWORDS.items():

                matches = [w for w in words if w in content]

                if matches:

                    findings.append(
                        f"{category}: {', '.join(matches)}"
                    )

                    score += len(matches) * 5


            # -----------------------------
            # VULNERABILITY CHECK
            # -----------------------------
            vulnerabilities = []

            if "Server" in headers:
                vulnerabilities.append(
                    f"Server exposed: {headers['Server']}"
                )

            if "X-Frame-Options" not in headers:
                vulnerabilities.append(
                    "Missing Clickjacking protection"
                )

            if "Content-Security-Policy" not in headers:
                vulnerabilities.append(
                    "Missing CSP protection"
                )


            # -----------------------------
            # DISPLAY RESULTS
            # -----------------------------
            col1, col2 = st.columns(2)

            with col1:

                st.subheader("🧠 AI Findings")

                if findings:
                    for f in findings:
                        st.warning(f)
                else:
                    st.success("No threats detected")


                st.subheader("🛡 Vulnerabilities")

                if vulnerabilities:
                    for v in vulnerabilities:
                        st.error(v)
                else:
                    st.success("No major vulnerabilities")


            with col2:

                st.subheader("📊 Risk Meter")

                st.metric(
                    "Risk Score",
                    score,
                    delta="HIGH" if score > 15 else "LOW"
                )

                st.progress(min(score,100))


                # Gauge Chart
                fig, ax = plt.subplots()

                ax.barh(["Risk"], [score])

                ax.set_xlim(0,100)

                st.pyplot(fig)


            # -----------------------------
            # SAVE LOG
            # -----------------------------
            log = {

                "Timestamp": datetime.now(),

                "URL": target_url,

                "Risk Score": score,

                "Findings": "|".join(findings),

                "Vulnerabilities": "|".join(vulnerabilities)

            }

            df = pd.DataFrame([log])

            if not os.path.exists(DB_FILE):

                df.to_csv(DB_FILE, index=False)

            else:

                df.to_csv(
                    DB_FILE,
                    mode="a",
                    header=False,
                    index=False
                )


            # -----------------------------
            # GENERATE PDF
            # -----------------------------
            generate_pdf(
                target_url,
                score,
                findings
            )


            with open(PDF_FILE, "rb") as f:

                st.download_button(
                    "📄 Download Investigation Report",
                    f,
                    file_name="report.pdf"
                )


            st.success("Scan Complete")


        except Exception as e:

            st.error(f"Error: {e}")


# -----------------------------
# HISTORY DASHBOARD
# -----------------------------
if os.path.exists(DB_FILE):

    st.markdown("---")

    st.subheader("📜 Investigation History")

    data = pd.read_csv(DB_FILE)

    st.dataframe(
        data,
        use_container_width=True
    )


    st.subheader("📈 Risk Trend")

    chart = data[["Timestamp","Risk Score"]]

    chart["Timestamp"] = pd.to_datetime(chart["Timestamp"])

    chart = chart.set_index("Timestamp")

    st.line_chart(chart)