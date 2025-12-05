from typing import Dict
import PyPDF2
from docx import Document
from app.utils.logger import logger


class FileParser:
    """Parse different file types and extract text"""

    @staticmethod
    def parse_pdf(file_path: str) -> Dict[str, any]:
        """Parse PDF file and return text with metadata"""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                num_pages = len(pdf_reader.pages)

                text_content = []
                for page_num, page in enumerate(pdf_reader.pages, 1):
                    page_text = page.extract_text()
                    text_content.append({
                        'page': page_num,
                        'text': page_text
                    })

                full_text = "\n\n".join([p['text'] for p in text_content])

                return {
                    'text': full_text,
                    'pages': num_pages,
                    'page_contents': text_content
                }
        except Exception as e:
            logger.error(f"Error parsing PDF: {e}")
            raise

    @staticmethod
    def parse_docx(file_path: str) -> Dict[str, any]:
        """Parse DOCX file and return text with metadata"""
        try:
            doc = Document(file_path)

            paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
            full_text = "\n\n".join(paragraphs)

            return {
                'text': full_text,
                'paragraphs': len(paragraphs)
            }
        except Exception as e:
            logger.error(f"Error parsing DOCX: {e}")
            raise

    @staticmethod
    def parse_txt(file_path: str) -> Dict[str, any]:
        """Parse TXT file and return text"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                text = file.read()

            return {
                'text': text,
                'characters': len(text)
            }
        except Exception as e:
            logger.error(f"Error parsing TXT: {e}")
            raise

    @staticmethod
    def parse_file(file_path: str, file_type: str) -> Dict[str, any]:
        """Parse file based on type"""
        parsers = {
            'pdf': FileParser.parse_pdf,
            'docx': FileParser.parse_docx,
            'txt': FileParser.parse_txt
        }

        parser = parsers.get(file_type.lower())
        if not parser:
            raise ValueError(f"Unsupported file type: {file_type}")

        return parser(file_path)
