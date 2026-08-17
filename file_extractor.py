import io
import PyPDF2
import openpyxl


class FileExtractor:

    def extract(self, file_bytes: bytes, filename: str = "") -> str:
        filename_lower = filename.lower()
        if filename_lower.endswith(".xlsx") or filename_lower.endswith(".xls"):
            return self._extract_from_excel(file_bytes)
        else:
            return self._extract_from_pdf(file_bytes)

    def _extract_from_pdf(self, file_bytes: bytes) -> str:
        text_parts = []
        try:
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
            if pdf_reader.is_encrypted:
                try:
                    pdf_reader.decrypt("")
                except Exception:
                    return ""
            for page_num, page in enumerate(pdf_reader.pages):
                try:
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(
                            f"--- Page {page_num + 1} ---\n{page_text.strip()}"
                        )
                except Exception:
                    continue
        except Exception as e:
            raise ValueError(f"Failed to parse PDF: {str(e)}")
        return "\n\n".join(text_parts)

    def _extract_from_excel(self, file_bytes: bytes) -> str:
        text_parts = []
        try:
            wb = openpyxl.load_workbook(io.BytesIO(file_bytes), data_only=True)
            for sheet_name in wb.sheetnames:
                ws = wb[sheet_name]
                text_parts.append(f"--- Sheet: {sheet_name} ---")
                for row in ws.iter_rows():
                    row_values = []
                    for cell in row:
                        if cell.value is not None:
                            row_values.append(str(cell.value).strip())
                    if row_values:
                        text_parts.append(" | ".join(row_values))
        except Exception as e:
            raise ValueError(f"Failed to parse Excel file: {str(e)}")
        return "\n".join(text_parts)
