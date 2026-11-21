
import streamlit as st
import pandas as pd
import io

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit

from document_analyzer import extract_text_from_pdf, analyze_compliance
from compliance_checker import check_compliance
from database import save_document


# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="AI Compliance Monitoring Agent",
    page_icon="⚖️",
    layout="wide"
)

# ---------------- SESSION STATE ----------------

if "results" not in st.session_state:
    st.session_state["results"] = []

if "ai_report" not in st.session_state:
    st.session_state["ai_report"] = ""

if "filename" not in st.session_state:
    st.session_state["filename"] = ""

if "extracted_text" not in st.session_state:
    st.session_state["extracted_text"] = ""


# ---------------- SIDEBAR NAVIGATION ----------------

st.sidebar.title("Navigation")

menu = st.sidebar.selectbox(
    "Choose an option",
    [
        "Dashboard",
        "Upload Legal Document",
        "Compliance Checker",
        "Regulatory Updates"
    ]
)


# ---------------- PDF REPORT GENERATOR ----------------

def generate_pdf_report(report_text):

    pdf_buffer = io.BytesIO()

    pdf = canvas.Canvas(pdf_buffer, pagesize=A4)

    width, height = A4
    y = height - 50

    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(50, y, "AI Compliance Monitoring Report")

    y -= 40

    pdf.setFont("Helvetica", 9)

    for paragraph in report_text.split("\n"):

        paragraph = paragraph.encode(
            "latin-1", "replace"
        ).decode("latin-1")

        if not paragraph.strip():
            y -= 10
            continue

        lines = simpleSplit(
            paragraph,
            "Helvetica",
            9,
            width - 100
        )

        for line in lines:

            if y < 50:
                pdf.showPage()
                pdf.setFont("Helvetica", 9)
                y = height - 50

            pdf.drawString(50, y, line)
            y -= 14

    pdf.save()

    pdf_buffer.seek(0)

    return pdf_buffer.getvalue()


# ---------------- DASHBOARD ----------------

if menu == "Dashboard":

    st.title("⚖️ AI Compliance Monitoring Agent")

    st.write(
        "Monitor Indian business compliance documents "
        "and identify requirements for review."
    )

    st.divider()

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Documents Uploaded",
            1 if st.session_state["filename"] else 0
        )

    with col2:
        st.metric(
            "Compliance Categories",
            len(st.session_state["results"])
        )

    with col3:
        st.metric(
            "Analysis Status",
            "Ready" if st.session_state["ai_report"] else "Pending"
        )

    st.subheader("Recently Uploaded Documents")

    if st.session_state["filename"]:

        st.write("📄", st.session_state["filename"])

    else:

        st.info("No documents uploaded yet.")

    st.caption(
        "This application provides preliminary compliance screening "
        "and is not a substitute for professional legal advice."
    )


# ---------------- UPLOAD LEGAL DOCUMENT ----------------

elif menu == "Upload Legal Document":

    st.title("Upload Legal Document")

    uploaded_file = st.file_uploader(
        "Choose a PDF document",
        type=["pdf"]
    )

    if uploaded_file is not None:

        st.success(f"Selected: {uploaded_file.name}")

        if st.button("Analyze Document"):

            with st.spinner("Reading document..."):

                uploaded_file.seek(0)

                extracted_text = extract_text_from_pdf(
                    uploaded_file
                )

            if not extracted_text or extracted_text.startswith(
                "Error reading PDF:"
            ):

                st.error(
                    extracted_text if extracted_text
                    else "No readable text found in this PDF."
                )

            else:

                st.session_state["extracted_text"] = extracted_text

                st.session_state["filename"] = uploaded_file.name

                try:

                    save_document(
                        uploaded_file.name,
                        extracted_text
                    )

                except Exception as error:

                    st.warning(
                        f"Document database warning: {error}"
                    )

                with st.spinner("Checking compliance..."):

                    results = check_compliance(
                        extracted_text
                    )

                st.session_state["results"] = results

                with st.spinner(
                    "Generating AI Compliance Report..."
                ):

                    ai_report = analyze_compliance(
                        extracted_text
                    )

                st.session_state["ai_report"] = ai_report

                st.success("Document analyzed successfully!")

    # DISPLAY SAVED ANALYSIS

    if st.session_state["extracted_text"]:

        st.divider()

        st.subheader("AI Compliance Analysis")

        ai_report = st.session_state["ai_report"]

        if ai_report.startswith("Gemini API Error:"):

            st.error(ai_report)

        else:

            st.markdown(ai_report)

        # PDF DOWNLOAD

        pdf_data = generate_pdf_report(
            ai_report
        )

        st.download_button(
            label="Download Compliance Report PDF",
            data=pdf_data,
            file_name="Compliance_Report.pdf",
            mime="application/pdf"
        )

        # EXTRACTED TEXT

        st.subheader("Extracted Text")

        st.text_area(
            "PDF Content",
            st.session_state["extracted_text"],
            height=200
        )

        # COMPLIANCE SCREENING RESULTS

        st.subheader("Compliance Screening Results")

        results = st.session_state["results"]

        if results:

            if isinstance(results, list):

                result_df = pd.DataFrame(results)

            elif isinstance(results, dict):

                result_df = pd.DataFrame([results])

            else:

                result_df = pd.DataFrame({
                    "Result": [str(results)]
                })

            st.dataframe(
                result_df,
                use_container_width=True
            )

        else:

            st.info("No compliance screening results available.")

        st.warning(
            "These are preliminary keyword-based screening results, "
            "not a legal compliance determination."
        )


# ---------------- COMPLIANCE CHECKER ----------------

elif menu == "Compliance Checker":

    st.header("Compliance Checker")

    if st.session_state["results"]:

        st.write(
            "Document:",
            st.session_state["filename"]
        )

        results = st.session_state["results"]

        if isinstance(results, list):

            result_df = pd.DataFrame(results)

        elif isinstance(results, dict):

            result_df = pd.DataFrame([results])

        else:

            result_df = pd.DataFrame({
                "Result": [str(results)]
            })

        st.dataframe(
            result_df,
            use_container_width=True
        )

    else:

        st.info("Upload and analyze a PDF first.")


# ---------------- REGULATORY UPDATES ----------------

elif menu == "Regulatory Updates":

    st.header("Regulatory Updates")

    st.info(
        "Regulatory monitoring will be added "
        "in the next development phase."
    )
