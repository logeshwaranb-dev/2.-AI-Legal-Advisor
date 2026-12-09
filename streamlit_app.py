import os
from io import BytesIO

import requests
import streamlit as st


API_BASE_URL = os.getenv(
    "API_BASE_URL",
    "http://127.0.0.1:8000"
)


st.set_page_config(
    page_title="AI Legal Advisor",
    page_icon="⚖️",
    layout="wide"
)


# USE CASE: Display a consistent application heading and explain the tool's limitations.
def display_header():
    st.title("⚖️ AI Legal Advisor")
    st.write(
        "Upload an agreement, review its key terms and potential risks, "
        "and ask questions using contract evidence."
    )
    st.warning(
        "This tool provides automated contract analysis, not legal advice. "
        "Have important agreements reviewed by a qualified lawyer."
    )


# USE CASE: Send an uploaded PDF or DOCX contract to the FastAPI backend.
def upload_contract(uploaded_file):
    try:
        files = {
            "file": (
                uploaded_file.name,
                uploaded_file.getvalue(),
                uploaded_file.type
            )
        }

        response = requests.post(
            f"{API_BASE_URL}/contracts/upload",
            files=files,
            timeout=300
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        st.error(f"Contract upload failed: {error}")
        return None


# USE CASE: Display the contract summary returned by the backend.
def display_summary(summary):
    st.subheader("Contract Summary")

    if not isinstance(summary, dict):
        st.info("No summary is available.")
        return

    for category, details in summary.items():
        with st.expander(category.replace("_", " ").title()):

            if not isinstance(details, dict):
                st.write(details)
                continue

            st.write(details.get("answer", "No information available."))

            evidence = details.get("evidence", [])

            if evidence:
                st.caption("Supporting evidence")

                for item in evidence:
                    if isinstance(item, dict):
                        st.write(item.get("text", item))
                    else:
                        st.write(item)


# USE CASE: Display missing clauses, risky clauses, and potential contradictions.
def display_risk_report(risk_report):
    st.subheader("Contract Risk Analysis")

    if not isinstance(risk_report, dict):
        st.info("No risk analysis is available.")
        return

    total_findings = risk_report.get("total_findings", 0)

    st.metric(
        "Total Potential Findings",
        total_findings
    )

    sections = [
        ("Missing Clauses", "missing_clauses"),
        ("Risky Clauses", "risky_clauses"),
        ("Potential Contradictions", "contradictions")
    ]

    for title, key in sections:
        findings = risk_report.get(key, [])

        with st.expander(f"{title} ({len(findings)})"):

            if not findings:
                st.success("No findings in this category.")
                continue

            for index, finding in enumerate(findings, start=1):

                st.markdown(f"**Finding {index}**")

                if isinstance(finding, dict):

                    st.write(
                        f"Risk level: {finding.get('risk_level', 'Not specified')}"
                    )

                    st.write(
                        finding.get("description", "No description available.")
                    )

                    evidence = finding.get("evidence")

                    if evidence:
                        st.caption("Evidence")
                        st.write(evidence)

                    page_number = finding.get("page_number")

                    if page_number:
                        st.caption(f"Page: {page_number}")

                else:
                    st.write(finding)

                st.divider()


# USE CASE: Ask a question about the uploaded contract using the backend RAG endpoint.
def ask_contract_question(filename, question):
    try:
        response = requests.post(
            f"{API_BASE_URL}/contracts/ask",
            json={
                "filename": filename,
                "question": question,
                "top_k": 3
            },
            timeout=120
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        st.error(f"Unable to answer the question: {error}")
        return None


# USE CASE: Format the contract summary and risk findings into a downloadable review report.
def generate_review_report(filename, result):
    summary = result.get("contract_summary", {})
    risk_report = result.get("risk_report", {})

    lines = [
        "AI LEGAL ADVISOR - CONTRACT REVIEW REPORT",
        "=" * 50,
        f"Contract: {filename}",
        f"Total Pages: {result.get('total_pages', 'N/A')}",
        f"Total Clauses: {result.get('total_clauses', 'N/A')}",
        "",
        "CONTRACT SUMMARY",
        "=" * 50
    ]

    for category, details in summary.items():

        lines.append("")
        lines.append(category.replace("_", " ").title())

        if isinstance(details, dict):
            lines.append(
                details.get("answer", "No information available.")
            )
        else:
            lines.append(str(details))

    lines.extend([
        "",
        "RISK ANALYSIS",
        "=" * 50,
        f"Total Potential Findings: {risk_report.get('total_findings', 0)}"
    ])

    sections = [
        ("Missing Clauses", "missing_clauses"),
        ("Risky Clauses", "risky_clauses"),
        ("Potential Contradictions", "contradictions")
    ]

    for title, key in sections:

        lines.extend(["", title, "-" * 30])

        findings = risk_report.get(key, [])

        if not findings:
            lines.append("No findings.")
            continue

        for index, finding in enumerate(findings, start=1):

            lines.append(f"Finding {index}:")

            if isinstance(finding, dict):
                lines.append(
                    f"Risk Level: {finding.get('risk_level', 'Not specified')}"
                )
                lines.append(
                    f"Description: {finding.get('description', 'N/A')}"
                )
                lines.append(
                    f"Evidence: {finding.get('evidence', 'N/A')}"
                )
                lines.append(
                    f"Page: {finding.get('page_number', 'N/A')}"
                )
            else:
                lines.append(str(finding))

    lines.extend([
        "",
        "=" * 50,
        "DISCLAIMER",
        "This report is an automated review aid, not legal advice. "
        "Findings may be incomplete and should be verified by a qualified lawyer."
    ])

    return "\n".join(lines)


# USE CASE: Run the Streamlit application and manage the contract review workflow.
def main():
    display_header()

    st.sidebar.header("Backend Configuration")
    st.sidebar.write(f"API: {API_BASE_URL}")

    uploaded_file = st.file_uploader(
        "Upload your agreement",
        type=["pdf", "docx"],
        help="Supported formats: PDF and DOCX."
    )

    if uploaded_file is None:
        st.info("Upload a PDF or DOCX agreement to begin.")
        return

    if st.button("Analyze Contract", type="primary"):

        with st.spinner("Uploading and analyzing your contract..."):

            response = upload_contract(uploaded_file)

        if response:
            result = response.get("result", {})

            if result.get("status") == "success":
                st.session_state["contract_result"] = result
                st.session_state["contract_filename"] = uploaded_file.name
                st.session_state.pop("last_question_result", None)
                st.success("Contract analyzed successfully.")
            else:
                st.error("The backend did not complete contract analysis.")

    result = st.session_state.get("contract_result")
    filename = st.session_state.get("contract_filename")

    if not result or not filename:
        return

    st.divider()

    st.subheader("Contract Details")

    col1, col2, col3 = st.columns(3)

    col1.metric("Pages", result.get("total_pages", 0))
    col2.metric("Clauses", result.get("total_clauses", 0))
    col3.metric("Stored Clauses", result.get("stored_clauses", 0))

    tab1, tab2, tab3 = st.tabs([
        "Summary",
        "Risk Analysis",
        "Ask Questions"
    ])

    with tab1:
        display_summary(result.get("contract_summary", {}))

    with tab2:
        display_risk_report(result.get("risk_report", {}))

    with tab3:
        st.subheader("Ask Your Contract")

        question = st.text_input(
            "Enter your question",
            placeholder="Example: What is the payment deadline?"
        )

        if st.button("Ask AI"):
            if not question.strip():
                st.warning("Enter a question first.")
            else:
                with st.spinner("Searching contract evidence..."):
                    answer = ask_contract_question(
                        filename,
                        question.strip()
                    )

                if answer:
                    st.session_state["last_question_result"] = answer

        answer = st.session_state.get("last_question_result")

        if answer:
            st.markdown("### Answer")
            st.write(answer.get("answer", "No answer available."))

            st.caption(f"Status: {answer.get('status', 'unknown')}")

            st.markdown("### Supporting Evidence")

            evidence = answer.get("evidence", [])

            if evidence:
                for item in evidence:
                    st.write(item)
            else:
                st.info("No supporting evidence was returned.")

    st.divider()

    report = generate_review_report(filename, result)

    st.download_button(
        label="Download Contract Review Report",
        data=BytesIO(report.encode("utf-8")),
        file_name=f"{Path(filename).stem}_review_report.txt",
        mime="text/plain"
    )


if __name__ == "__main__":
    from pathlib import Path
    main()