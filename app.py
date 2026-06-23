import streamlit as st
import matplotlib.pyplot as plt
from reportlab.pdfgen import canvas

from utils import (
    extract_text_from_pdf,
    extract_skills,
    calculate_ats_score
)

# ---------------- CONFIG ----------------
st.set_page_config(
    page_title="Resume AI Screener",
    page_icon="🧠",
    layout="wide"
)

# ---------------- UI ----------------
st.title("🧠 AI Resume Screener")
st.caption("Upload resume and job description to get ATS analysis")

uploaded_file = st.file_uploader("📄 Upload Resume", type=["pdf"])
job_desc = st.text_area("📝 Paste Job Description")

# ---------------- REPORT ----------------
def create_report(ats_score, resume_skills, missing_skills):
    file_name = "resume_report.pdf"
    c = canvas.Canvas(file_name)

    c.drawString(50, 800, "Resume ATS Report")
    c.drawString(50, 780, f"ATS Score: {ats_score}%")
    c.drawString(50, 760, f"Skills Found: {len(resume_skills)}")
    c.drawString(50, 740, f"Missing Skills: {len(missing_skills)}")

    y = 700
    c.drawString(50, y, "Missing Skills:")
    y -= 20

    for skill in missing_skills:
        c.drawString(70, y, f"- {skill}")
        y -= 20

    c.save()
    return file_name

# ---------------- MAIN ----------------
if uploaded_file and job_desc:

    resume_text = extract_text_from_pdf(uploaded_file)

    resume_skills = extract_skills(resume_text)
    job_skills = extract_skills(job_desc)

    missing_skills = list(set(job_skills) - set(resume_skills))

    ats_score = calculate_ats_score(resume_text, job_desc)

    st.subheader("📊 ATS Score")
    st.metric("Score", f"{ats_score}%")

    st.progress(min(int(ats_score), 100))

    # PIE CHART SAFE
    matched = len(job_skills) - len(missing_skills)
    missing = len(missing_skills)

    if job_skills:
        fig, ax = plt.subplots()
        ax.pie(
            [matched, missing],
            labels=["Matched", "Missing"],
            autopct="%1.1f%%"
        )
        st.pyplot(fig)

    st.subheader("❌ Missing Skills")
    st.write(missing_skills if missing_skills else "None 🎉")

    # REPORT SAFE DOWNLOAD
    report_file = create_report(ats_score, resume_skills, missing_skills)

    with open(report_file, "rb") as f:
        st.download_button(
            "📄 Download Report",
            f,
            file_name="ATS_Report.pdf",
            mime="application/pdf"
        )

    st.success("Done 🚀")