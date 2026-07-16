import utils.http_session
import utils.transport
import utils.session
import streamlit as st
import matplotlib.pyplot as plt
from reportlab.pdfgen import canvas

st.set_page_config(
    page_title="Resume AI Screener",
    page_icon="🧠",
    layout="wide"
)

from utils import (
    extract_text_from_pdf,
    extract_skills,
    calculate_ats_score
)

# ----------------- UI STYLE -----------------
st.markdown("""
<style>
.main {
    background-color: #0e1117;
}

h1 {
    text-align: center;
    color: #4CAF50;
}

.block-container {
    padding-top: 2rem;
}
</style>
""", unsafe_allow_html=True)

# ----------------- SIDEBAR -----------------
st.sidebar.title("🧠 AI Resume Screener")
st.sidebar.markdown("""
### Features
- 📄 Resume Parsing  
- 🛠 Skill Extraction  
- ❌ Missing Skills  
- 📊 ATS Score  
- 📄 PDF Report  
""")

st.sidebar.info("Built with Streamlit + AI Logic")

# ----------------- HEADER -----------------
st.title("🧠 AI Resume Screener")
st.caption("Upload resume and job description to get ATS analysis")

# ----------------- INPUTS -----------------
uploaded_file = st.file_uploader("📄 Upload Resume", type=["pdf"])
job_desc = st.text_area("📝 Paste Job Description")

# ----------------- PDF REPORT -----------------
def create_report(ats_score, resume_skills, missing_skills):

    file_name = "resume_report.pdf"
    c = canvas.Canvas(file_name)

    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, 800, "Resume ATS Report")

    c.setFont("Helvetica", 12)
    c.drawString(50, 760, f"ATS Score: {ats_score}%")
    c.drawString(50, 740, f"Skills Found: {len(resume_skills)}")
    c.drawString(50, 720, f"Missing Skills: {len(missing_skills)}")

    y = 680
    c.drawString(50, y, "Missing Skills:")
    y -= 20

    for skill in missing_skills:
        c.drawString(70, y, f"- {skill}")
        y -= 20

    c.save()
    return file_name

# ----------------- MAIN LOGIC -----------------
if uploaded_file:

    st.success("Resume uploaded successfully ✅")

    resume_text = extract_text_from_pdf(uploaded_file)

    st.subheader("📄 Resume Preview")
    st.text_area("Extracted Text", resume_text, height=250)

    resume_skills = extract_skills(resume_text)

    st.subheader("🛠 Resume Skills")
    st.write(", ".join(resume_skills) if resume_skills else "No skills found")

if job_desc:

    job_skills = extract_skills(job_desc)

    st.subheader("🎯 Job Skills")
    st.write(", ".join(job_skills))

    missing_skills = list(set(job_skills) - set(resume_skills))

    st.subheader("❌ Missing Skills")
    st.write(", ".join(missing_skills) if missing_skills else "None 🎉")

    ats_score = calculate_ats_score(resume_text, job_desc)

    # ----------------- DASHBOARD -----------------
    st.subheader("📊 ATS Dashboard")

    col1, col2, col3 = st.columns(3)

    col1.metric("ATS Score", f"{ats_score}%")
    col2.metric("Skills Found", len(resume_skills))
    col3.metric("Missing Skills", len(missing_skills))

    st.progress(min(int(ats_score), 100))

    if ats_score >= 80:
        st.success("🏆 Excellent Match")
    elif ats_score >= 60:
        st.warning("⚠️ Good Match")
    else:
        st.error("❌ Needs Improvement")

    # ----------------- PIE CHART -----------------
    st.subheader("📈 Skill Match Chart")

    if job_skills:

        matched = len(job_skills) - len(missing_skills)
        matched = max(matched, 0)

        missing = len(missing_skills)

        fig, ax = plt.subplots()

        ax.pie(
            [matched, missing],
            labels=["Matched Skills", "Missing Skills"],
            autopct="%1.1f%%",
            startangle=90
        )

        ax.axis("equal")
        st.pyplot(fig)

    # ----------------- RECOMMENDATIONS -----------------
    st.subheader("💡 Suggestions")

    if missing_skills:
        for skill in missing_skills:
            st.info(f"Improve: {skill}")
    else:
        st.success("Perfect Match 🎉")

    # ----------------- REPORT -----------------
    report_file = create_report(
        ats_score,
        resume_skills,
        missing_skills
    )

    with open(report_file, "rb") as pdf:
        st.download_button(
            "📄 Download ATS Report",
            pdf,
            file_name="ATS_Report.pdf",
            mime="application/pdf"
        )

    st.success("🎉 Analysis Complete")
    st.balloons()
     