from io import BytesIO
from pypdf import PdfReader

def extract_pdf_text(pdf_bytes: bytes) -> str:
    try:
        reader = PdfReader(BytesIO(pdf_bytes))
        if reader.is_encrypted:
            raise ValueError("PDF is password-protected. Upload an unlocked PDF.")
        text = "\n".join(page.extract_text() or "" for page in reader.pages).strip()
        if len(text) < 40:
            raise ValueError("Not enough readable text. Scanned PDFs are not supported yet.")
        return text[:30000]
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("The PDF is damaged or could not be read.") from exc
