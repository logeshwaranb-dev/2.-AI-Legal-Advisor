
# ============================================================
# PROJECT: AI LEGAL ADVISOR
# MODULE: Document Loader Tests
# PURPOSE: Test PDF and DOCX extraction functionality.
# ============================================================

import pymupdf as fitz
import pytest

from docx import Document

from app.services.document_loader import extract_document


# USE CASE: Create a temporary PDF agreement for testing.
def create_pdf(path):

    pdf = fitz.open()

    page = pdf.new_page()

    page.insert_text(
        (72, 72),
        "RENTAL AGREEMENT\nMonthly rent is INR 12000."
    )

    pdf.save(path)
    pdf.close()


# USE CASE: Create a temporary Word agreement for testing.
def create_docx(path):

    document = Document()

    document.add_paragraph("RENTAL AGREEMENT")

    document.add_paragraph("Monthly rent is INR 12000.")

    document.save(path)


# USE CASE: Verify that PDF text and page numbers are extracted correctly.
def test_pdf_extraction(tmp_path):

    file_path = tmp_path / "sample.pdf"

    create_pdf(file_path)

    result = extract_document(str(file_path))

    assert len(result) == 1
    assert result[0]["page_number"] == 1
    assert "12000" in result[0]["text"]


# USE CASE: Verify that Word document text is extracted correctly.
def test_docx_extraction(tmp_path):

    file_path = tmp_path / "sample.docx"

    create_docx(file_path)

    result = extract_document(str(file_path))

    assert "12000" in result[0]["text"]
    assert result[0]["page_number"] is None


# USE CASE: Verify that missing files produce a clear error.
def test_missing_file():

    with pytest.raises(FileNotFoundError):
        extract_document("missing.pdf")


# USE CASE: Verify that unsupported document formats are rejected.
def test_unsupported_file(tmp_path):

    file_path = tmp_path / "sample.txt"

    file_path.write_text("Sample text")

    with pytest.raises(ValueError):
        extract_document(str(file_path))


# USE CASE: Verify that empty uploaded files are rejected.
def test_empty_file(tmp_path):

    file_path = tmp_path / "empty.pdf"

    file_path.write_bytes(b"")

    with pytest.raises(ValueError):
        extract_document(str(file_path))



# USE CASE: Verify that contract details stored inside Word tables are extracted.
def test_docx_table_extraction(tmp_path):

    file_path = tmp_path / "table_agreement.docx"

    document = Document()

    document.add_paragraph("RENTAL AGREEMENT")

    table = document.add_table(
        rows=2,
        cols=2
    )

    table.cell(0, 0).text = "Payment"
    table.cell(0, 1).text = "Amount"

    table.cell(1, 0).text = "Monthly Rent"
    table.cell(1, 1).text = "INR 15000"

    document.save(file_path)

    result = extract_document(str(file_path))

    extracted_text = result[0]["text"]

    assert "Payment" in extracted_text
    assert "Amount" in extracted_text
    assert "Monthly Rent" in extracted_text
    assert "INR 15000" in extracted_text



# USE CASE: Verify that Word document headers and footers are extracted.
def test_docx_header_footer_extraction(tmp_path):

    file_path = tmp_path / "header_footer_agreement.docx"

    document = Document()

    document.add_paragraph("RENTAL AGREEMENT")

    section = document.sections[0]

    section.header.paragraphs[0].text = "ABC COMPANY - CONFIDENTIAL"

    section.footer.paragraphs[0].text = "Agreement Reference: AGR-2026-001"

    document.save(file_path)

    result = extract_document(str(file_path))

    extracted_text = result[0]["text"]

    assert "ABC COMPANY - CONFIDENTIAL" in extracted_text
    assert "AGR-2026-001" in extracted_text
