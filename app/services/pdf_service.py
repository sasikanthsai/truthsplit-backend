import pymupdf


def extract_text_from_pdf(pdf_content: bytes) -> str:
    """
    Extract text from PDF bytes uploaded through FastAPI.
    """

    try:
        document = pymupdf.open(
            stream=pdf_content,
            filetype="pdf"
        )

        extracted_text = []

        for page_number, page in enumerate(document):

            page_text = page.get_text("text")

            if page_text and page_text.strip():
                extracted_text.append(page_text)

        document.close()

        full_text = "\n".join(extracted_text)

        return full_text.strip()

    except Exception as error:

        print(f"\nPDF extraction error: {error}")

        raise Exception(
            f"Failed to extract text from PDF: {error}"
        )