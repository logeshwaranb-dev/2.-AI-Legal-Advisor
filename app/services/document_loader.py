
# ============================================================
# PROJECT: AI LEGAL ADVISOR
# MODULE: Document Loader
# PURPOSE: Extract text from PDF and Word agreements.
# ============================================================

from pathlib import Path

import pymupdf as fitz
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph


SUPPORTED_EXTENSIONS = {".pdf", ".docx"}


# USE CASE: Extract selectable text from every PDF page while preserving page numbers.
def extract_pdf(file_path: str) -> list[dict]:

    pages = []

    with fitz.open(file_path) as pdf:

        for page_number, page in enumerate(pdf, start=1):

            text = page.get_text("text").strip()

            if text:
                pages.append({
                    "page_number": page_number,
                    "text": text,
                    "source": Path(file_path).name
                })

    if not pages:
        raise ValueError(
            "No readable text found in this PDF. "
            "It may be a scanned document or image-only PDF. "
            "OCR processing is not currently supported."
        )

    return pages


# USE CASE: Extract paragraphs and tables from a Word document in their original order.
def extract_container_text(container) -> list[str]:

    content = []

    for block in container.iter_inner_content():

        if isinstance(block, Paragraph):

            text = block.text.strip()

            if text:
                content.append(text)

        elif isinstance(block, Table):

            for row in block.rows:

                cells = []

                for cell in row.cells:

                    cell_text = " ".join(
                        paragraph.text.strip()
                        for paragraph in cell.paragraphs
                        if paragraph.text.strip()
                    )

                    cells.append(cell_text)

                row_text = " | ".join(cells)

                if row_text.strip(" |"):
                    content.append(row_text)

    return content


# USE CASE: Extract paragraphs, tables, headers, and footers from a Word agreement.
def extract_docx(file_path: str) -> list[dict]:

    document = Document(file_path)

    content = []

    # Extract the main document body in reading order.
    content.extend(
        extract_container_text(document)
    )

    # Extract section headers and footers.
    processed_headers = set()
    processed_footers = set()

    for section in document.sections:

        header = section.header

        header_content = extract_container_text(header)
        header_text = "\n".join(header_content).strip()

        if header_text and header_text not in processed_headers:

            content.append(
                "DOCUMENT HEADER:\n" + header_text
            )

            processed_headers.add(header_text)

        footer = section.footer

        footer_content = extract_container_text(footer)
        footer_text = "\n".join(footer_content).strip()

        if footer_text and footer_text not in processed_footers:

            content.append(
                "DOCUMENT FOOTER:\n" + footer_text
            )

            processed_footers.add(footer_text)

    if not content:
        raise ValueError(
            "No readable text found in this DOCX document."
        )

    return [{
        "page_number": None,
        "text": "\n".join(content),
        "source": Path(file_path).name
    }]


# USE CASE: Validate the uploaded file and select the correct document extractor.
def extract_document(file_path: str) -> list[dict]:

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    if path.stat().st_size == 0:
        raise ValueError("Uploaded file is empty.")

    extension = path.suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            "Unsupported file format. Please upload PDF or DOCX."
        )

    if extension == ".pdf":
        return extract_pdf(str(path))

    if extension == ".docx":
        return extract_docx(str(path))

    raise ValueError("Unable to identify document format.")
