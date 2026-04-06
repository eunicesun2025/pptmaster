"""
Script to create template.pptx with required layouts.
Run this once to generate the template file.
"""

from pptx import Presentation
from pptx.util import Inches, Pt


def create_template():
    """Create PPT template with 4 required layouts."""
    prs = Presentation()

    # Layout 0: Title + Bullet Points
    bullet_slide_layout = prs.slide_layouts[1]  # Use existing bullet layout
    slide = prs.slides.add_slide(bullet_slide_layout)
    slide.shapes.title.text = "Layout 0: Title + Bullet Points"
    for shape in slide.shapes:
        if shape.has_text_frame and shape != slide.shapes.title:
            text_frame = shape.text_frame
            text_frame.clear()
            text_frame.text = "• Key point 1\n• Key point 2\n• Key point 3"
            break

    # Layout 1: Title + Table
    # Create a slide with table placeholder
    title_only_layout = prs.slide_layouts[5]  # Title only layout
    slide = prs.slides.add_slide(title_only_layout)
    slide.shapes.title.text = "Layout 1: Title + Table"
    # Add a sample table
    left = Inches(1)
    top = Inches(2)
    width = Inches(8)
    height = Inches(3)
    table = slide.shapes.add_table(3, 3, left, top, width, height).table
    table.columns[0].width = Inches(2.66)
    table.columns[1].width = Inches(2.66)
    table.columns[2].width = Inches(2.66)

    # Set headers
    table.cell(0, 0).text = "From"
    table.cell(0, 1).text = "To"
    table.cell(0, 2).text = "Purpose"

    # Set sample data
    table.cell(1, 0).text = "System A"
    table.cell(1, 1).text = "System B"
    table.cell(1, 2).text = "Data transfer"

    table.cell(2, 0).text = "Service X"
    table.cell(2, 1).text = "Database"
    table.cell(2, 2).text = "Persist results"

    # Layout 2: Section Header
    blank_layout = prs.slide_layouts[6]  # Blank layout
    slide = prs.slides.add_slide(blank_layout)
    left = Inches(1)
    top = Inches(3)
    width = Inches(8)
    height = Inches(1)
    textbox = slide.shapes.add_textbox(left, top, width, height)
    text_frame = textbox.text_frame
    text_frame.text = "Layout 2: Section Header"
    text_frame.paragraphs[0].font.size = Pt(44)
    text_frame.paragraphs[0].font.bold = True
    text_frame.paragraphs[0].alignment = 1  # Center

    # Layout 3: Deep Dive Layout
    title_body_layout = prs.slide_layouts[1]  # Title and Content layout
    slide = prs.slides.add_slide(title_body_layout)
    slide.shapes.title.text = "Layout 3: Deep Dive"
    for shape in slide.shapes:
        if shape.has_text_frame and shape != slide.shapes.title:
            text_frame = shape.text_frame
            text_frame.clear()
            text_frame.text = (
                "## Overview\nBrief description of the module\n\n"
                "## Key Mechanism\nHow it works technically\n\n"
                "## Impact\nBusiness value and outcomes"
            )
            break

    # Save template
    prs.save("template.pptx")
    print("✅ Template created successfully: template.pptx")
    print("The template contains 4 layouts:")
    print("  - Layout 0: Title + Bullet Points")
    print("  - Layout 1: Title + Table")
    print("  - Layout 2: Section Header")
    print("  - Layout 3: Deep Dive Layout")


if __name__ == "__main__":
    create_template()
