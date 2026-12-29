import os
import io
import re
import streamlit as st

from dotenv import load_dotenv
from google import genai
from pdf_reader import extract_text_from_pdf

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)
from xml.sax.saxutils import escape


# Load environment variables
load_dotenv()


# Initialize session state
if "resume_text" not in st.session_state:
    st.session_state.resume_text = ""

if "job_description" not in st.session_state:
    st.session_state.job_description = ""

if "analysis_done" not in st.session_state:
    st.session_state.analysis_done = False

if "analysis_text" not in st.session_state:
    st.session_state.analysis_text = ""

if "ats_text" not in st.session_state:
    st.session_state.ats_text = ""

if "improvement_text" not in st.session_state:
    st.session_state.improvement_text = ""


# Gemini API configuration
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("GEMINI_API_KEY not found. Please check your .env file.")
    st.stop()

client = genai.Client(api_key=api_key)

MODEL = "gemini-3.5-flash-lite"


# Streamlit page configuration
st.set_page_config(
    page_title="Resume Analyzer",
    page_icon="📄",
    layout="wide"
)


# Application title
st.title("📄 AI Resume Analyzer")

st.write(
    "Analyze your resume against a job description using Gemini AI."
)


# Resume upload
st.subheader("1. Upload Your Resume")

uploaded_file = st.file_uploader(
    "Upload your resume (PDF)",
    type=["pdf"]
)


# Job description
st.subheader("2. Job Description")

job_description = st.text_area(
    "Paste the job description here",
    height=200,
    placeholder="Paste the complete job description..."
)


# Analyze resume button
if st.button("Analyze Resume"):

    if uploaded_file is None:
        st.error("Please upload a resume PDF.")

    elif not job_description.strip():
        st.error("Please enter a job description.")

    else:
        with st.spinner("Analyzing your resume..."):

            try:
                # Save uploaded resume
                with open("uploaded_resume.pdf", "wb") as f:
                    f.write(uploaded_file.getbuffer())

                # Extract resume text
                resume_text = extract_text_from_pdf(
                    "uploaded_resume.pdf"
                )

                if not resume_text.strip():
                    st.error("Could not extract text from PDF.")
                    st.stop()

                # Save data in session state
                st.session_state.resume_text = resume_text
                st.session_state.job_description = job_description
                st.session_state.analysis_done = False
                st.session_state.improvement_text = ""

                # Resume matching prompt
                match_prompt = f"""
                Analyze the following resume against the job description.

                RESUME:
                {resume_text}

                JOB DESCRIPTION:
                {job_description}

                Evaluate:
                1. Matching skills
                2. Missing skills
                3. Relevant experience
                4. Education
                5. Resume formatting
                6. Job relevance

                Give a detailed analysis with suggestions.
                """

                # Gemini resume analysis
                response = client.models.generate_content(
                    model=MODEL,
                    contents=match_prompt
                )

                st.session_state.analysis_text = response.text or ""

                # ATS analysis prompt
                ats_prompt = f"""
                Evaluate this resume for ATS compatibility.

                Resume:
                {resume_text}

                Job Description:
                {job_description}

                Evaluate:
                1. Keyword matching
                2. Relevant skills
                3. Education and experience
                4. Resume formatting
                5. Job description alignment

                Give an ATS score out of 100.
                Explain the score and suggest improvements.

                Format the total score clearly as:
                ATS Score: XX/100
                """

                # Gemini ATS analysis
                ats_response = client.models.generate_content(
                    model=MODEL,
                    contents=ats_prompt
                )

                st.session_state.ats_text = ats_response.text or ""

                st.session_state.analysis_done = True

            except Exception as e:
                st.error(f"Analysis failed: {e}")


# Display analysis results
if st.session_state.analysis_done:

    st.success("Resume analysis completed!")

    st.subheader("Resume Analysis Results")

    st.markdown(st.session_state.analysis_text)

    # ATS analysis
    st.subheader("ATS Score Analysis")

    st.markdown(st.session_state.ats_text)

    # ATS Score Dashboard
    st.subheader("ATS Score Dashboard")

    ats_match = re.search(
        r"ATS Score:\s*(\d+)\s*/\s*100",
        st.session_state.ats_text,
        re.IGNORECASE
    )

    if ats_match:

        total_score = int(ats_match.group(1))

        st.metric(
            "Overall ATS Score",
            f"{total_score}/100"
        )

        st.progress(
            min(max(total_score, 0), 100) / 100
        )

    else:
        st.warning(
            "Could not extract overall ATS score."
        )

    # PDF Report Download
    st.subheader("Download Your Report")

    pdf_buffer = io.BytesIO()

    pdf = SimpleDocTemplate(
        pdf_buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    story = []

    story.append(
        Paragraph(
            "AI Resume Analyzer Report",
            styles["Title"]
        )
    )

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "Resume Analysis Results",
            styles["Heading1"]
        )
    )

    story.append(Spacer(1, 10))

    for line in st.session_state.analysis_text.splitlines():

        if line.strip():

            story.append(
                Paragraph(
                    escape(line),
                    styles["BodyText"]
                )
            )

            story.append(Spacer(1, 5))

    story.append(Spacer(1, 15))

    story.append(
        Paragraph(
            "ATS Score Analysis",
            styles["Heading1"]
        )
    )

    story.append(Spacer(1, 10))

    for line in st.session_state.ats_text.splitlines():

        if line.strip():

            story.append(
                Paragraph(
                    escape(line),
                    styles["BodyText"]
                )
            )

            story.append(Spacer(1, 5))

    # Include improvement report if generated
    if st.session_state.improvement_text:

        story.append(Spacer(1, 15))

        story.append(
            Paragraph(
                "Resume Improvements",
                styles["Heading1"]
            )
        )

        for line in st.session_state.improvement_text.splitlines():

            if line.strip():

                story.append(
                    Paragraph(
                        escape(line),
                        styles["BodyText"]
                    )
                )

                story.append(Spacer(1, 5))

    pdf.build(story)

    st.download_button(
        label="📥 Download ATS Report PDF",
        data=pdf_buffer.getvalue(),
        file_name="resume_analysis_report.pdf",
        mime="application/pdf"
    )


    # Resume Improvement Generator
    st.divider()

    st.subheader("✨ Resume Improvement Generator")

    if st.button("Generate Resume Improvements"):

        with st.spinner("Generating improvements..."):

            try:

                improvement_prompt = f"""
                Improve this resume for the given job description.

                RESUME:
                {st.session_state.resume_text}

                JOB DESCRIPTION:
                {st.session_state.job_description}

                Suggest:

                1. Improved professional summary
                2. Better resume bullet points
                3. Missing keywords
                4. Skills to highlight
                5. ATS improvements

                Do not invent qualifications or experience.
                Only suggest improvements based on the provided resume.
                """

                improvement_response = client.models.generate_content(
                    model=MODEL,
                    contents=improvement_prompt
                )

                st.session_state.improvement_text = (
                    improvement_response.text or ""
                )

            except Exception as e:
                st.error(f"Improvement failed: {e}")

    # Display improvements outside the button condition
    if st.session_state.improvement_text:

        st.subheader("Your Resume Improvements")

        st.markdown(st.session_state.improvement_text)

        # Download Resume Improvements as PDF

        improvement_buffer = io.BytesIO()

        improvement_pdf = SimpleDocTemplate(
            improvement_buffer,
            pagesize=A4,
            rightMargin=40,
            leftMargin=40,
            topMargin=40,
            bottomMargin=40
        )

        styles = getSampleStyleSheet()

        improvement_story = []

        improvement_story.append(
            Paragraph(
                "Resume Improvement Report",
                styles["Title"]
            )
        )

        improvement_story.append(Spacer(1, 20))

        for line in st.session_state.improvement_text.splitlines():

            if line.strip():
                improvement_story.append(
                    Paragraph(
                        escape(line),
                        styles["BodyText"]
                    )
                )
                improvement_story.append(Spacer(1, 5))

        improvement_pdf.build(improvement_story)

        st.download_button(
            label="Download Resume Improvements PDF",
            data=improvement_buffer.getvalue(),
            file_name="resume_improvements.pdf",
            mime="application/pdf"
        )