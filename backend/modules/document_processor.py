"""
Document processing module - Parse Word and PowerPoint files.

Learning Note - Why python-docx and python-pptx?
------------------------------------------------
These libraries let us read document content WITHOUT needing
Microsoft Office installed. They parse the XML structure inside
.docx and .pptx files.

python-docx: Read Word documents
python-pptx: Read/create PowerPoint presentations
"""

from docx import Document
from pptx import Presentation
from typing import Dict, List
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class DocumentProcessor:
    """Process uploaded documents and extract content."""

    @staticmethod
    def parse_word_document(file_path: Path) -> Dict:
        """
        Parse a Word document and extract all content.

        Args:
            file_path: Path to .docx file

        Returns:
            Dict with:
            - text: Full document text
            - paragraphs: List of paragraph texts
            - headings: List of heading texts
            - tables: List of table data
            - word_count: Total word count
            - has_tables: Boolean if tables exist
        """
        try:
            doc = Document(file_path)

            # Extract paragraphs
            paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]

            # Extract headings (styles that start with 'Heading')
            headings = [
                para.text
                for para in doc.paragraphs
                if para.style.name.startswith('Heading') and para.text.strip()
            ]

            # Extract tables
            tables = []
            for table in doc.tables:
                table_data = []
                for row in table.rows:
                    row_data = [cell.text for cell in row.cells]
                    table_data.append(row_data)
                tables.append(table_data)

            # Full text
            text = "\n".join(paragraphs)

            return {
                "text": text,
                "paragraphs": paragraphs,
                "headings": headings,
                "tables": tables,
                "word_count": len(text.split()),
                "has_tables": len(tables) > 0
            }
        except Exception as e:
            logger.error(f"Error parsing Word document: {e}")
            raise ValueError(f"Failed to parse Word document: {str(e)}")

    @staticmethod
    def parse_pptx_document(file_path: Path) -> Dict:
        """
        Parse a PowerPoint document and extract all content.

        Args:
            file_path: Path to .pptx file

        Returns:
            Dict with:
            - slides: List of slide content
            - total_slides: Number of slides
            - text: All text combined
            - word_count: Total word count
        """
        try:
            prs = Presentation(file_path)

            slides_content = []
            all_text = []

            for i, slide in enumerate(prs.slides, start=1):
                slide_data = {
                    "slide_number": i,
                    "title": "",
                    "content": [],
                    "notes": ""
                }

                # Extract title
                if slide.shapes.title:
                    slide_data["title"] = slide.shapes.title.text
                    all_text.append(slide.shapes.title.text)

                # Extract all text from shapes
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text:
                        if shape != slide.shapes.title:  # Don't duplicate title
                            slide_data["content"].append(shape.text)
                            all_text.append(shape.text)

                # Extract notes
                if slide.has_notes_slide:
                    notes_frame = slide.notes_slide.notes_text_frame
                    if notes_frame:
                        slide_data["notes"] = notes_frame.text
                        all_text.append(notes_frame.text)

                slides_content.append(slide_data)

            return {
                "slides": slides_content,
                "total_slides": len(slides_content),
                "text": "\n".join(all_text),
                "word_count": len(" ".join(all_text).split())
            }
        except Exception as e:
            logger.error(f"Error parsing PowerPoint document: {e}")
            raise ValueError(f"Failed to parse PowerPoint document: {str(e)}")

    @staticmethod
    def extract_structure(parsed_doc: Dict, doc_type: str) -> Dict:
        """
        Extract high-level document structure.

        Used by AI to understand document organization.

        Args:
            parsed_doc: Parsed document data
            doc_type: Either "docx" or "pptx"

        Returns:
            Dict with sections, has_images, has_tables, headings
        """
        if doc_type == "docx":
            return {
                "sections": parsed_doc.get("headings", []),
                "has_images": False,  # TODO: Implement image detection
                "has_tables": parsed_doc.get("has_tables", False),
                "headings": parsed_doc.get("headings", [])
            }
        elif doc_type == "pptx":
            slide_titles = [
                s.get("title", f"Slide {s['slide_number']}")
                for s in parsed_doc.get("slides", [])
            ]
            return {
                "sections": slide_titles,
                "has_images": False,  # TODO: Implement
                "has_tables": False,   # TODO: Implement
                "headings": slide_titles
            }
        else:
            return {
                "sections": [],
                "has_images": False,
                "has_tables": False,
                "headings": []
            }
