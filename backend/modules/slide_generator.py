"""
Slide Generator module - Create PowerPoint files using python-pptx.

Learning Note - python-pptx Basics:
-----------------------------------
python-pptx creates .pptx files programmatically.

Key concepts:
- Presentation: The .pptx file
- Slides: Individual pages
- Layouts: Pre-defined slide templates
- Shapes: Text boxes, images, etc.
- Placeholders: Slots for title, content, etc.

Example:
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    slide.shapes.title.text = "My Title"
    prs.save('output.pptx')
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pathlib import Path
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)


class SlideGenerator:
    """Generate PowerPoint presentations from slide content."""

    def __init__(self, template_name: str = "clean_modern"):
        """
        Initialize with template.

        Args:
            template_name: Name of template to use
        """
        self.template_name = template_name
        self.prs = Presentation()

        # Configure default dimensions (16:9 widescreen)
        self.prs.slide_width = Inches(10)
        self.prs.slide_height = Inches(7.5)

        logger.info(f"SlideGenerator initialized with template: {template_name}")

    def add_title_slide(self, title: str, subtitle: str = "") -> None:
        """
        Add title slide (cover page).

        Layout: Large title, optional subtitle.

        Args:
            title: Presentation title
            subtitle: Optional subtitle or author info
        """
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[0])

        # Set title
        if slide.shapes.title:
            slide.shapes.title.text = title

        # Set subtitle if exists and placeholder available
        if subtitle and len(slide.placeholders) > 1:
            slide.placeholders[1].text = subtitle

        logger.debug(f"Added title slide: {title}")

    def add_content_slide(
        self,
        title: str,
        bullets: List[str],
        notes: str = ""
    ) -> None:
        """
        Add content slide with title and bullet points.

        Layout: Title at top, bullets in content area.

        Args:
            title: Slide title
            bullets: List of bullet point texts
            notes: Presenter notes
        """
        # Use layout 1 (Title and Content)
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[1])

        # Set title
        if slide.shapes.title:
            slide.shapes.title.text = title

        # Add bullets to content placeholder
        if len(slide.placeholders) > 1:
            content = slide.placeholders[1]
            text_frame = content.text_frame
            text_frame.clear()

            for bullet_text in bullets:
                p = text_frame.add_paragraph()
                p.text = bullet_text
                p.level = 0
                p.font.size = Pt(18)

        # Add presenter notes
        if notes:
            notes_slide = slide.notes_slide
            text_frame = notes_slide.notes_text_frame
            text_frame.text = notes

        logger.debug(f"Added content slide: {title}")

    def add_two_column_slide(
        self,
        title: str,
        left_bullets: List[str],
        right_bullets: List[str],
        notes: str = ""
    ) -> None:
        """
        Add two-column slide.

        Layout: Title at top, two columns of bullets.

        Args:
            title: Slide title
            left_bullets: Left column bullet points
            right_bullets: Right column bullet points
            notes: Presenter notes
        """
        # Use layout 3 (Two Content) if available, otherwise use layout 1
        try:
            slide = self.prs.slides.add_slide(self.prs.slide_layouts[3])

            # Set title
            if slide.shapes.title:
                slide.shapes.title.text = title

            # Left column
            if len(slide.placeholders) > 1:
                left_content = slide.placeholders[1]
                left_frame = left_content.text_frame
                left_frame.clear()
                for bullet in left_bullets:
                    p = left_frame.add_paragraph()
                    p.text = bullet
                    p.font.size = Pt(16)

            # Right column
            if len(slide.placeholders) > 2:
                right_content = slide.placeholders[2]
                right_frame = right_content.text_frame
                right_frame.clear()
                for bullet in right_bullets:
                    p = right_frame.add_paragraph()
                    p.text = bullet
                    p.font.size = Pt(16)

            # Add notes
            if notes:
                notes_slide = slide.notes_slide
                notes_slide.notes_text_frame.text = notes

            logger.debug(f"Added two-column slide: {title}")
        except IndexError:
            # Fallback to single column if two-column layout not available
            logger.warning("Two-column layout not available, falling back to single column")
            all_bullets = left_bullets + right_bullets
            self.add_content_slide(title, all_bullets, notes)

    def generate_from_plan(self, slides_data: List[Dict]) -> None:
        """
        Generate complete presentation from slide data.

        Args:
            slides_data: List of slide content dicts from AI
        """
        logger.info(f"Generating presentation with {len(slides_data)} slides")

        for i, slide_data in enumerate(slides_data):
            layout_type = slide_data.get("layout_type", "title_and_content")
            title = slide_data.get("title", "")
            bullets = slide_data.get("bullets", [])
            notes = slide_data.get("notes", "")

            try:
                if layout_type == "title_slide":
                    subtitle = bullets[0] if bullets else ""
                    self.add_title_slide(title, subtitle=subtitle)

                elif layout_type == "title_and_content":
                    self.add_content_slide(title, bullets, notes)

                elif layout_type == "two_content":
                    # Split bullets between two columns
                    mid = len(bullets) // 2
                    self.add_two_column_slide(
                        title,
                        bullets[:mid],
                        bullets[mid:],
                        notes
                    )

                elif layout_type == "title_only":
                    # Title only slide (no content)
                    slide = self.prs.slides.add_slide(self.prs.slide_layouts[5])
                    if slide.shapes.title:
                        slide.shapes.title.text = title
                    if notes:
                        slide.notes_slide.notes_text_frame.text = notes

                else:  # Default to content slide
                    self.add_content_slide(title, bullets, notes)

            except Exception as e:
                logger.error(f"Error creating slide {i+1}: {e}")
                # Continue with next slide instead of failing completely
                continue

        logger.info("Presentation generation completed")

    def save(self, output_path: Path) -> Path:
        """
        Save presentation to file.

        Args:
            output_path: Path where to save the .pptx file

        Returns:
            Path to saved file
        """
        try:
            self.prs.save(str(output_path))
            logger.info(f"Presentation saved to: {output_path}")
            return output_path
        except Exception as e:
            logger.error(f"Error saving presentation: {e}")
            raise ValueError(f"Failed to save presentation: {str(e)}")
