import PyPDF2
from io import BytesIO

def extract_pdf_text(pdf_bytes: bytes) -> str:
    pdf_reader = PyPDF2.PdfReader(BytesIO(pdf_bytes))
    text = ""
    for page in pdf_reader.pages:
        text += page.extract_text() or ""
    return text.strip()

