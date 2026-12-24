"""Read text from PDF resumes (pypdf). Never changes the file and never logs resume content."""
import logging
from dataclasses import dataclass

logging.getLogger("pypdf").setLevel(logging.ERROR)  # keep file fragments out of the logs

MIN_TEXT_CHARS = 150      # fewer characters than this: probably a scanned image
MAX_PAGES = 12
MAX_CHARS = 60000

STATUS_MESSAGES = {
    'scanned': ('This PDF looks like a scanned image, so no text could be read. HireFlow does not support OCR '
                '(reading text from images). Please upload a text-based PDF, for example exported from Word or '
                'Google Docs.'),
    'encrypted': 'This PDF is password protected, so it cannot be read. Upload an unprotected copy.',
    'unreadable': 'This PDF could not be read. It may be damaged. Try exporting it again.',
    'unsupported': 'Only PDF resumes can be analysed. Upload a PDF version of your resume.',
    'unavailable': 'PDF reading is not installed on this server (the "pypdf" package is missing).',
}


@dataclass
class PdfText:
    text: str
    pages: int
    status: str  # ok / scanned / encrypted / unreadable / unsupported / unavailable

    @property
    def ok(self):
        return self.status == 'ok'

    @property
    def message(self):
        return STATUS_MESSAGES.get(self.status, '')


def extract_pdf_text(fileobj):
    try:
        from pypdf import PdfReader
    except ImportError:
        return PdfText('', 0, 'unavailable')
    try:
        reader = PdfReader(fileobj)
        if reader.is_encrypted:
            try:
                unlocked = reader.decrypt('')
            except Exception:
                unlocked = 0
            if not unlocked:
                return PdfText('', 0, 'encrypted')
        total_pages = len(reader.pages)
        parts, size = [], 0
        for page in reader.pages[:MAX_PAGES]:
            piece = page.extract_text() or ''
            parts.append(piece)
            size += len(piece)
            if size > MAX_CHARS:
                break
    except Exception:
        return PdfText('', 0, 'unreadable')
    text = '\n'.join(parts)[:MAX_CHARS]
    status = 'ok' if len(text.strip()) >= MIN_TEXT_CHARS else 'scanned'
    return PdfText(text, total_pages, status)


def resume_text(resume):
    """Text of a Resume model instance (only PDFs are supported)."""
    if resume.file_type != 'pdf':
        return PdfText('', 0, 'unsupported')
    try:
        with resume.file.open('rb') as handle:
            return extract_pdf_text(handle)
    except Exception:
        return PdfText('', 0, 'unreadable')
