# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

PPTMaster is a local Python tool that generates structured PowerPoint presentations from user input using LLM. The tool prioritizes content structure and business logic over visual design, following a "conclusion-first" reporting approach.

## Tech Stack

- **Python 3.10+**
- **Streamlit** - Frontend UI
- **Qwen API** - LLM integration for content structuring
- **python-pptx** - PPT file generation

## Architecture

```
app.py                 # Streamlit entry point and UI
llm.py                 # Qwen API integration
ppt_generator.py       # PPT generation logic using python-pptx
template.pptx          # PPT template with predefined layouts
prompt.txt             # Fixed prompt template for LLM
```

### Key Design Constraints

1. **Layouts are fixed** - All PPT layouts must come from `template.pptx`. No dynamic layout creation.
2. **Content over design** - Prioritize correctness of content structure over visual appeal.
3. **Conclusion-first** - All slide titles must be conclusion statements, not descriptions.

### Layout Mapping

The template contains these layouts (accessed by index):

| Layout Index | Purpose |
|--------------|---------|
| 0 | Title + Bullet Points (Context, Action Items) |
| 1 | Title + Table (Architecture, Modules) |
| 2 | Section Header |
| 3 | Deep Dive Layout (single key module) |

### Content Structure Flow

LLM output must follow this structure:
1. Context
2. System Overview / Architecture
3. Modules (multiple slides)
4. Deep Dive (only 1 key module)
5. Action Items

Each section maps to a specific layout in the template.

## Development Commands

```bash
# Install dependencies
pip install streamlit python-pptx requests

# Run the application
streamlit run app.py

# Run with file watching for development
streamlit run app.py --server.fileWatcherType=poll
```

## Table Generation Rules

When LLM outputs structured data (e.g., from→to relationships):
```markdown
| From | To | Purpose |
```

For general items:
```markdown
| Item | Description |
```

## Important Notes

- The prompt in `prompt.txt` is the single source of truth for LLM behavior
- All PPT content flows through the LLM → Markdown → PPT pipeline
- Qwen API integration should handle errors gracefully and show clear error messages in the UI
- The tool is designed for local use - no authentication system is needed
