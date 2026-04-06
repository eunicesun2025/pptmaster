"""
PPT generation using python-pptx with predefined template.
Supports new table-based format from updated prompt.
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from typing import List, Dict, Optional, Tuple
import re


class PPTGenerator:
    """Generate PowerPoint presentations from structured markdown content."""

    def __init__(self, template_path: str = "template.pptx"):
        """
        Initialize PPT generator with template.

        Args:
            template_path: Path to PPT template file

        Raises:
            FileNotFoundError: If template file doesn't exist
        """
        try:
            self.prs = Presentation(template_path)
        except FileNotFoundError:
            raise FileNotFoundError(f"PPT template not found: {template_path}")

        # Validate template has required layouts
        if len(self.prs.slide_layouts) < 4:
            raise ValueError(
                f"Template must have at least 4 layouts. Found: {len(self.prs.slide_layouts)}"
            )

    def parse_new_format_content(self, markdown_content: str) -> Tuple[List[Dict], List[Dict]]:
        """
        Parse new table-based markdown format.

        Args:
            markdown_content: Structured markdown from LLM

        Returns:
            Tuple of (main_slides, appendix_slides)
        """
        main_slides = []
        appendix_slides = []

        lines = markdown_content.strip().split("\n")

        # Parse state
        in_main_section = True
        in_table = False
        current_table_headers = []
        current_table_rows = []
        current_slide_title = None
        current_slide_description = None

        for line in lines:
            line = line.strip()

            # Check for section headers
            if "A)" in line or "PPT 提纲" in line or "Main Content" in line.lower():
                in_main_section = True
                continue

            if "B)" in line or "Appendix" in line or "附件" in line:
                in_main_section = False
                continue

            # Check for table header
            if line.startswith("|") and "|---" in line:
                in_table = True
                if lines.index(line) > 0:
                    header_line = lines[lines.index(line) - 1].strip()
                    if header_line.startswith("|"):
                        current_table_headers = [h.strip() for h in header_line.split("|")[1:-1]]
                continue

            # Table row
            if line.startswith("|") and in_table and not "|---" in line:
                cells = [c.strip() for c in line.split("|")[1:-1]]
                if cells:
                    current_table_rows.append(cells)
                continue

            # End of table (empty line or new section)
            if in_table and (not line or line.startswith("#")):
                if current_table_headers and current_table_rows:
                    # Determine title from first row or use default
                    if current_table_rows:
                        title = current_table_rows[0][0] if current_table_rows[0] else "Slide"
                        # Remove row that was used as title
                        data_rows = current_table_rows[1:] if len(current_table_rows) > 1 else current_table_rows

                        slide_data = {
                            "title": title,
                            "layout": 1 if len(current_table_headers) > 2 else 0,
                            "table_headers": current_table_headers,
                            "table_rows": data_rows,
                            "description": ""
                        }

                        if in_main_section:
                            main_slides.append(slide_data)
                        else:
                            appendix_slides.append(slide_data)

                # Reset table state
                in_table = False
                current_table_headers = []
                current_table_rows = []

            # Extract Context/Overview section (non-table content)
            if "Context" in line or "全览" in line or "Overview" in line:
                # Create bullet point slide for context
                if in_main_section:
                    bullet_points = []
                    idx = lines.index(line)
                    for next_line in lines[idx+1:idx+6]:
                        if next_line.strip() and not next_line.startswith("|") and not next_line.startswith("#"):
                            bullet_points.append(next_line.strip().lstrip("-•*").strip())
                        elif next_line.startswith("|"):
                            break

                    if bullet_points:
                        main_slides.insert(0, {
                            "title": "Context & Overview",
                            "layout": 0,
                            "content": bullet_points
                        })

        return main_slides, appendix_slides

    def parse_markdown_content(self, markdown_content: str) -> List[Dict]:
        """
        Parse markdown content - auto-detects format.

        Args:
            markdown_content: Structured markdown from LLM

        Returns:
            List of slide dictionaries with layout and content info
        """
        # Try new format first
        if "|" in markdown_content and ("A)" in markdown_content or "PPT 提纲" in markdown_content):
            main_slides, appendix_slides = self.parse_new_format_content(markdown_content)
            # Combine main and appendix
            all_slides = main_slides + appendix_slides
            if all_slides:
                return all_slides

        # Fallback to original format parsing
        return self._parse_original_format(markdown_content)

    def _parse_original_format(self, markdown_content: str) -> List[Dict]:
        """Parse original format with **Layout:** markers."""
        slides = []
        current_slide = None
        in_table = False
        table_headers = []

        lines = markdown_content.strip().split("\n")

        for line in lines:
            line = line.strip()

            # Slide title (## or ###)
            if line.startswith("##") or line.startswith("###"):
                if current_slide:
                    slides.append(current_slide)
                title = re.sub(r"^#+\s*", "", line).strip()
                current_slide = {"title": title, "layout": None, "content": []}
                in_table = False

            # Layout specification
            elif "**Layout:" in line or "Layout:" in line:
                if current_slide:
                    layout_match = re.search(r"Layout:\s*(\d+)", line)
                    if layout_match:
                        current_slide["layout"] = int(layout_match.group(1))

            # Table header
            elif line.startswith("|") and "|---" in line:
                in_table = True
                if lines.index(line) > 0:
                    header_line = lines[lines.index(line) - 1].strip()
                    if header_line.startswith("|"):
                        table_headers = [h.strip() for h in header_line.split("|")[1:-1]]
                        if current_slide:
                            current_slide["table_headers"] = table_headers
                            current_slide["table_rows"] = []

            # Table row
            elif line.startswith("|") and in_table and current_slide:
                if "|---" not in line:
                    cells = [c.strip() for c in line.split("|")[1:-1]]
                    if cells and len(cells) == len(current_slide.get("table_headers", [])):
                        current_slide.setdefault("table_rows", []).append(cells)

            # Bullet point
            elif line.startswith("-") and current_slide:
                content = line.lstrip("-").strip()
                if content:
                    current_slide["content"].append(content)

        if current_slide:
            slides.append(current_slide)

        return slides

    def create_presentation(self, markdown_content: str) -> Presentation:
        """
        Create PowerPoint presentation from markdown content.

        Args:
            markdown_content: Structured markdown from LLM

        Returns:
            Presentation object ready to save

        Raises:
            ValueError: If markdown parsing fails or layout is invalid
        """
        # Remove default blank slide if exists
        if len(self.prs.slides) > 0:
            rId = self.prs.slides._sldIdLst[0].rId
            self.prs.part.drop_rel(rId)
            del self.prs.slides._sldIdLst[0]

        # Parse markdown
        slide_data = self.parse_markdown_content(markdown_content)

        # Create slides
        for slide_info in slide_data:
            layout_idx = slide_info.get("layout", 0)
            if layout_idx >= len(self.prs.slide_layouts):
                layout_idx = 0

            slide_layout = self.prs.slide_layouts[layout_idx]
            slide = self.prs.slides.add_slide(slide_layout)

            # Set title
            if slide.shapes.title:
                slide.shapes.title.text = slide_info["title"]

            # Add content based on layout
            if layout_idx == 1 and "table_rows" in slide_info:
                self._add_table_to_slide(
                    slide,
                    slide_info.get("table_headers", []),
                    slide_info["table_rows"]
                )
            elif layout_idx == 3:
                self._add_text_content_to_slide(slide, slide_info.get("content", []))
            else:
                self._add_bullet_points_to_slide(slide, slide_info.get("content", []))

        return self.prs

    def _add_bullet_points_to_slide(self, slide, bullet_points: List[str]):
        """Add bullet points to slide text frame."""
        for shape in slide.shapes:
            if shape.has_text_frame and shape != slide.shapes.title:
                text_frame = shape.text_frame
                text_frame.clear()
                for i, point in enumerate(bullet_points):
                    if i > 0:
                        p = text_frame.add_paragraph()
                    else:
                        p = text_frame.paragraphs[0]
                    p.text = point
                    p.level = 0
                break

    def _add_text_content_to_slide(self, slide, content: List[str]):
        """Add text content to slide (for deep dive layout)."""
        for shape in slide.shapes:
            if shape.has_text_frame and shape != slide.shapes.title:
                text_frame = shape.text_frame
                text_frame.clear()
                for i, text in enumerate(content):
                    if i > 0:
                        p = text_frame.add_paragraph()
                    else:
                        p = text_frame.paragraphs[0]
                    p.text = text
                break

    def _add_table_to_slide(self, slide, headers: List[str], rows: List[List[str]]):
        """Add or replace table in slide."""
        for shape in slide.shapes:
            if shape.has_table:
                table = shape.table
                # Clear existing content
                for row in table.rows:
                    for cell in row.cells:
                        cell.text = ""

                # Set headers
                if len(headers) <= len(table.rows[0].cells):
                    for i, header in enumerate(headers):
                        table.rows[0].cells[i].text = header

                # Add data rows
                for i, row_data in enumerate(rows):
                    if i + 1 < len(table.rows):
                        row = table.rows[i + 1]
                        if len(row_data) <= len(row.cells):
                            for j, cell_text in enumerate(row_data):
                                row.cells[j].text = cell_text
                break

    def save(self, output_path: str):
        """
        Save presentation to file.

        Args:
            output_path: Path where to save the .pptx file
        """
        self.prs.save(output_path)


def create_ppt_from_markdown(
    markdown_content: str,
    template_path: str = "template.pptx",
    output_path: str = "output.pptx"
) -> str:
    """
    Convenience function to create PPT from markdown.

    Args:
        markdown_content: Structured markdown content
        template_path: Path to template file
        output_path: Where to save the output

    Returns:
        Path to saved PPT file
    """
    generator = PPTGenerator(template_path)
    generator.create_presentation(markdown_content)
    generator.save(output_path)
    return output_path
