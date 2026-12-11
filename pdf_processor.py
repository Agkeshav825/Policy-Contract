from pypdf import PdfReader
def extract_pages(path):
    """Return [(page_number, text)], numbered from 1 as in a PDF viewer."""
    return [(i,p.extract_text() or "") for i,p in enumerate(PdfReader(path).pages,1)]
