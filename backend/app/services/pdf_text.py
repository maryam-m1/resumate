from collections.abc import Iterator
from io import BytesIO

from langchain_core.document_loaders import BaseLoader
from langchain_core.documents import Document
from pypdf import PdfReader

from app.errors import EmptyPdfError

MINIMUM_CHARACTERS = 100


class ResumePdfLoader(BaseLoader):
    def __init__(self, pdf_bytes: bytes):
        self.pdf_bytes = pdf_bytes

    def lazy_load(self) -> Iterator[Document]:
        reader = PdfReader(BytesIO(self.pdf_bytes))
        for number, page in enumerate(reader.pages, start=1):
            yield Document(page_content=page.extract_text(), metadata={"page": number})


def extract_text(pdf_bytes: bytes) -> str:
    try:
        documents = ResumePdfLoader(pdf_bytes).load()
    except Exception as error:
        raise EmptyPdfError("This PDF could not be opened. Check that it is not damaged or password protected.") from error
    text = "\n".join(document.page_content for document in documents).replace("\x00", "").strip()
    if len("".join(text.split())) < MINIMUM_CHARACTERS:
        raise EmptyPdfError(
            "No readable text was found in this PDF. It looks like a scanned image, so upload a text-based PDF instead."
        )
    return text
