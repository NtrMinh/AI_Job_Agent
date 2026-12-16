
import pymupdf


def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extract text from a PDF CV.
    """

    extracted_text = []

    try:
        pdf = pymupdf.open(pdf_path)

        for page_number, page in enumerate(pdf, start=1):
            page_text = page.get_text("text")

            if page_text.strip():
                extracted_text.append(page_text)

        pdf.close()

    except Exception as error:
        print(f"Error reading PDF: {error}")
        return ""

    return "\n".join(extracted_text).strip()
