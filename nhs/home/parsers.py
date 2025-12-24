"""
Custom document parser for NHS content format.

The NHS document format uses text markers within Normal-styled paragraphs
instead of Word heading styles. This parser recognizes these markers and
produces intermediate elements for the NHSContentMapper.

Features:
- Preserves hyperlinks as <a> tags
- Extracts embedded images with alt text and captions
- Consolidates content into fewer rich text blocks
- Detects list patterns and converts to <ul><li>
"""

from html import escape

from docx import Document
from docx.oxml.ns import qn
from wagtail_content_import.parsers.base import DocumentParser

# XML namespaces used in docx
NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
}


class NHSDocxParser(DocumentParser):
    """
    Custom parser for NHS document format with text markers.

    Produces intermediate elements with these types:
    - "html": Rich text content (consolidated)
    - "heading": Text heading
    - "do_list": Do block items
    - "dont_list": Don't block items
    - "inset_text": Inset text content
    - "care_card": Care card with type (primary/urgent/immediate)
    - "nhs_image": Image with alt text and caption
    """

    # Text markers used in the NHS document format
    MARKERS = {
        # Structure markers
        "ASPECT_NAME": "Aspect name",
        "ASPECT_SUMMARY": "Aspect summary (up to 150 characters)",
        "HEADING": "Heading",
        "CONTENT": "Content",
        # Page metadata markers
        "SEARCH_DESCRIPTION": "Search description (Promote tab)",
        "LEAD_PARAGRAPH": "Lead paragraph",
        # Block type markers
        "DO_DONT_LIST": "[Do don't list]",
        "INSET_TEXT": "[Inset text]",
        "NON_URGENT_CARE_CARD": "[Non-urgent care card]",
        "URGENT_CARE_CARD": "[Urgent care card]",
        "IMMEDIATE_CARE_CARD": "[Immediate care card]",
        # Image markers
        "ALT_TEXT": "[Alt text]",
        "CAPTION": "[Caption]",
        # Special values
        "NO_VALUE": "-",
    }

    # Section markers that break content consolidation
    SECTION_MARKERS = {
        "Aspect name",
        "Aspect summary (up to 150 characters)",
        "Heading",
        "Content",
        "Search description (Promote tab)",
        "Lead paragraph",
        "[Do don't list]",
        "[Inset text]",
        "[Non-urgent care card]",
        "[Urgent care card]",
        "[Immediate care card]",
        "[Alt text]",
    }

    # Heading level markers
    HEADING_LEVELS = {"[H2]": 2, "[H3]": 3, "[H4]": 4}

    def __init__(self, document):
        self.document = Document(document)
        self.paragraphs = list(self.document.paragraphs)
        self.current_index = 0
        # Track the last paragraph that had an image (for [Alt text] lookback)
        self.last_image_paragraph_index = None
        # Page metadata extracted during parsing
        self.title = ""
        self.search_description = ""

    def parse(self):
        """Parse document and return intermediate format."""
        blocks = []
        title = self.document.core_properties.title

        while self.current_index < len(self.paragraphs):
            paragraph = self.paragraphs[self.current_index]
            text = paragraph.text.strip()

            # Track paragraphs with images
            if self._paragraph_has_image(paragraph):
                self.last_image_paragraph_index = self.current_index

            # Skip empty paragraphs and no-value markers
            if not text or text == self.MARKERS["NO_VALUE"]:
                self.current_index += 1
                continue

            result = self._parse_element(text, paragraph)
            if result:
                if isinstance(result, list):
                    blocks.extend(result)
                else:
                    blocks.append(result)

            self.current_index += 1

        # Use extracted title, fall back to document properties
        final_title = self.title or title or "Untitled"

        return {
            "title": final_title,
            "elements": blocks,
            "search_description": self.search_description,
        }

    def _parse_element(self, text, paragraph):
        """Route parsing based on text content."""
        # Aspect markers
        if text == self.MARKERS["ASPECT_NAME"]:
            return self._parse_aspect()

        # Do/Don't list
        if text == self.MARKERS["DO_DONT_LIST"]:
            return self._parse_do_dont_list()

        # Inset text
        if text == self.MARKERS["INSET_TEXT"]:
            return self._parse_inset_text()

        # Care cards
        if text in [
            self.MARKERS["NON_URGENT_CARE_CARD"],
            self.MARKERS["URGENT_CARE_CARD"],
            self.MARKERS["IMMEDIATE_CARE_CARD"],
        ]:
            return self._parse_care_card(text)

        # Heading section
        if text == self.MARKERS["HEADING"]:
            return self._parse_heading_section()

        # Content section marker - parse consolidated content
        if text == self.MARKERS["CONTENT"]:
            return self._parse_content_section()

        # Image markers
        if text == self.MARKERS["ALT_TEXT"]:
            return self._parse_image()

        # Aspect summary marker - skip the marker itself
        if text == self.MARKERS["ASPECT_SUMMARY"]:
            return None

        # Search description marker - extract for page metadata
        if text == self.MARKERS["SEARCH_DESCRIPTION"]:
            return self._parse_search_description()

        # Lead paragraph marker - parse content as rich text
        if text == self.MARKERS["LEAD_PARAGRAPH"]:
            return self._parse_lead_paragraph()

        # Caption marker on its own - skip (handled by _parse_image)
        if text == self.MARKERS["CAPTION"]:
            return None

        # Heading level markers on their own - skip
        if text in self.HEADING_LEVELS:
            return None

        # Regular paragraph outside of content section - convert to HTML
        return self._paragraph_to_html_block(paragraph)

    def _peek_next(self, offset=1):
        """Look ahead without advancing cursor."""
        idx = self.current_index + offset
        if idx < len(self.paragraphs):
            return self.paragraphs[idx].text.strip()
        return None

    def _peek_next_paragraph(self, offset=1):
        """Look ahead and return the paragraph object."""
        idx = self.current_index + offset
        if idx < len(self.paragraphs):
            return self.paragraphs[idx]
        return None

    def _get_next(self):
        """Advance cursor and return next paragraph."""
        self.current_index += 1
        if self.current_index < len(self.paragraphs):
            return self.paragraphs[self.current_index]
        return None

    def _get_next_text(self):
        """Advance cursor and return next paragraph text."""
        para = self._get_next()
        return para.text.strip() if para else None

    def _parse_heading_level(self):
        """Parse [H2], [H3], [H4] marker and return level as int."""
        text = self._peek_next()
        if text in self.HEADING_LEVELS:
            self._get_next()  # Consume the marker
            return self.HEADING_LEVELS[text]
        return 3  # Default heading level

    def _is_marker(self, text):
        """Check if text is a known marker."""
        if not text:
            return False
        return (
            text in self.MARKERS.values()
            or text.startswith("[")
            or text in self.HEADING_LEVELS
        )

    def _is_section_marker(self, text):
        """Check if text is a section marker that breaks content consolidation."""
        if not text:
            return False
        return text in self.SECTION_MARKERS or text in self.HEADING_LEVELS

    # =========================================================================
    # Hyperlink and formatting extraction
    # =========================================================================

    def _get_paragraph_hyperlinks(self, paragraph):
        """Extract hyperlinks from paragraph, returning {r_id: url} mapping."""
        hyperlinks = {}
        for hl in paragraph._element.findall(".//w:hyperlink", NS):
            r_id = hl.get(qn("r:id"))
            if r_id and r_id in self.document.part.rels:
                rel = self.document.part.rels[r_id]
                hyperlinks[r_id] = rel.target_ref
        return hyperlinks

    def _run_to_html(self, run_element):
        """Convert a single w:r element to HTML with formatting."""
        text_elem = run_element.find("w:t", NS)
        if text_elem is None or not text_elem.text:
            return ""

        text = escape(text_elem.text)

        # Check for formatting
        rPr = run_element.find("w:rPr", NS)
        if rPr is not None:
            if rPr.find("w:b", NS) is not None:
                text = f"<b>{text}</b>"
            if rPr.find("w:i", NS) is not None:
                text = f"<em>{text}</em>"

        return text

    def _runs_to_html(self, run_elements):
        """Convert multiple w:r elements to HTML."""
        return "".join(self._run_to_html(r) for r in run_elements)

    def _paragraph_to_html(self, paragraph):
        """Convert paragraph to HTML preserving hyperlinks and formatting."""
        hyperlinks = self._get_paragraph_hyperlinks(paragraph)

        html_parts = []
        for element in paragraph._element:
            tag = element.tag

            if tag == qn("w:hyperlink"):
                r_id = element.get(qn("r:id"))
                url = hyperlinks.get(r_id, "")
                link_text = self._runs_to_html(element.findall(".//w:r", NS))
                if url and link_text:
                    html_parts.append(f'<a href="{escape(url)}">{link_text}</a>')
                elif link_text:
                    html_parts.append(link_text)

            elif tag == qn("w:r"):
                html_parts.append(self._run_to_html(element))

        return "".join(html_parts)

    def _paragraph_to_html_block(self, paragraph, outer_tag="p"):
        """Convert paragraph to an HTML block element."""
        content = self._paragraph_to_html(paragraph)
        if not content.strip():
            return None
        return {"type": "html", "value": f"<{outer_tag}>{content}</{outer_tag}>"}

    def _paragraph_to_richtext(self, paragraph):
        """Convert paragraph to rich text HTML string (no wrapper tag)."""
        return self._paragraph_to_html(paragraph)

    # =========================================================================
    # List detection
    # =========================================================================

    def _looks_like_sentence(self, text):
        """Check if text looks like a full sentence vs list item."""
        if not text:
            return False
        # Ends with period and is reasonably long
        if text.endswith(".") and len(text) > 80:
            return True
        # Starts with common sentence patterns and is long enough
        sentence_starters = ["The ", "If ", "You ", "This ", "There ", "It ", "A "]
        return any(text.startswith(s) for s in sentence_starters) and len(text) > 60

    def _collect_list_items(self):
        """Collect subsequent paragraphs that look like list items."""
        items = []

        while True:
            peeked = self._peek_next()
            if not peeked or self._is_marker(peeked):
                break

            # Skip no-value markers
            if peeked == self.MARKERS["NO_VALUE"]:
                self._get_next()
                continue

            # List item heuristics:
            # - Short (< 150 chars typically)
            # - Doesn't look like a full sentence
            if len(peeked) < 150 and not self._looks_like_sentence(peeked):
                para = self._get_next()
                item_html = self._paragraph_to_html(para)
                if item_html:
                    items.append(item_html)
            else:
                break

        return items

    def _paragraph_to_html_with_lists(self, paragraph):
        """Convert paragraph to HTML, detecting list patterns."""
        text = paragraph.text.strip()

        # Check if this starts a list (ends with ':')
        if text.endswith(":"):
            # Peek ahead to see if followed by list items
            list_items = self._collect_list_items()
            if list_items:
                intro_html = f"<p>{self._paragraph_to_html(paragraph)}</p>"
                list_html = (
                    "<ul>" + "".join(f"<li>{item}</li>" for item in list_items) + "</ul>"
                )
                return intro_html + list_html

        # Regular paragraph
        content = self._paragraph_to_html(paragraph)
        if content.strip():
            return f"<p>{content}</p>"
        return ""

    # =========================================================================
    # Content section parsing (consolidation)
    # =========================================================================

    def _parse_content_section(self):
        """
        Parse content after 'Content' marker until next section.
        Consolidates multiple paragraphs into one rich text block.
        """
        blocks = []
        content_parts = []

        def flush_content():
            """Flush accumulated content to blocks."""
            nonlocal content_parts
            if content_parts:
                blocks.append({"type": "html", "value": "".join(content_parts)})
                content_parts = []

        while True:
            peeked = self._peek_next()
            if not peeked or self._is_section_marker(peeked):
                break

            if peeked == self.MARKERS["NO_VALUE"]:
                self._get_next()
                continue

            # Check for special block markers within content
            if peeked == self.MARKERS["DO_DONT_LIST"]:
                flush_content()
                self._get_next()  # Consume the marker
                result = self._parse_do_dont_list()
                if result:
                    blocks.append(result)
                continue

            if peeked == self.MARKERS["INSET_TEXT"]:
                flush_content()
                self._get_next()  # Consume the marker
                result = self._parse_inset_text()
                if result:
                    blocks.append(result)
                continue

            # Regular paragraph - add to content with list detection
            para = self._get_next()

            # Track images
            if self._paragraph_has_image(para):
                self.last_image_paragraph_index = self.current_index

            html = self._paragraph_to_html_with_lists(para)
            if html:
                content_parts.append(html)

        flush_content()
        return blocks if blocks else None

    # =========================================================================
    # Image support
    # =========================================================================

    def _paragraph_has_image(self, paragraph):
        """Check if paragraph contains an embedded image."""
        drawings = paragraph._element.findall(".//w:drawing", NS)
        return len(drawings) > 0

    def _extract_image_from_paragraph(self, paragraph):
        """Extract embedded image data from paragraph."""
        if paragraph is None:
            return None

        # Find blip elements (image references)
        blips = paragraph._element.findall(".//a:blip", NS)
        for blip in blips:
            embed_id = blip.get(qn("r:embed"))
            if embed_id and embed_id in self.document.part.rels:
                rel = self.document.part.rels[embed_id]
                image_part = rel.target_part
                return {
                    "content": image_part.blob,
                    "content_type": image_part.content_type,
                    "filename": image_part.partname.split("/")[-1],
                }
        return None

    def _parse_image(self):
        """
        Parse image with alt text and caption.

        Format:
        [paragraph with embedded image]
        [Alt text]
        <alt text value>
        [Caption]
        <caption value>
        """
        # Get alt text (next paragraph after [Alt text] marker)
        alt_text = self._get_next_text()
        if alt_text == self.MARKERS["NO_VALUE"]:
            alt_text = ""

        # Check for caption marker
        caption = ""
        if self._peek_next() == self.MARKERS["CAPTION"]:
            self._get_next()  # Consume [Caption] marker
            caption = self._get_next_text() or ""
            if caption == self.MARKERS["NO_VALUE"]:
                caption = ""

        # Extract image from the tracked image paragraph
        image_data = None
        if self.last_image_paragraph_index is not None:
            img_para = self.paragraphs[self.last_image_paragraph_index]
            image_data = self._extract_image_from_paragraph(img_para)

        if not image_data:
            return None

        return {
            "type": "nhs_image",
            "value": {
                "image_data": image_data,
                "alt_text": alt_text,
                "caption": caption,
            },
        }

    # =========================================================================
    # Block-specific parsers
    # =========================================================================

    def _parse_do_dont_list(self):
        """Parse a Do or Don't list block."""
        heading_level = self._parse_heading_level()

        # Get list type (Do or Don't)
        next_para = self._get_next()
        if not next_para:
            return None

        list_type = next_para.text.strip()
        is_do = list_type.lower() == "do"

        # Collect items until we hit another marker or section
        items = []
        while True:
            peeked = self._peek_next()
            if not peeked or self._is_marker(peeked):
                break
            if peeked == self.MARKERS["NO_VALUE"]:
                self._get_next()
                continue
            item_para = self._get_next()
            html = f"<p>{self._paragraph_to_html(item_para)}</p>"
            if html:
                items.append(html)

        return {
            "type": "do_list" if is_do else "dont_list",
            "value": {
                "heading_level": heading_level,
                "items": items,
            },
        }

    def _parse_inset_text(self):
        """Parse inset text block."""
        # Check for optional heading level marker
        self._parse_heading_level()  # Consume but don't use for inset

        content_parts = []
        while True:
            peeked = self._peek_next()
            if not peeked or self._is_marker(peeked):
                break
            if peeked == self.MARKERS["NO_VALUE"]:
                self._get_next()
                continue
            para = self._get_next()
            html = self._paragraph_to_html_with_lists(para)
            if html:
                content_parts.append(html)

        return {
            "type": "inset_text",
            "value": {"body": "".join(content_parts)},
        }

    def _parse_care_card(self, marker_text):
        """Parse care card block."""
        # Map marker to care card type
        type_map = {
            self.MARKERS["NON_URGENT_CARE_CARD"]: "primary",
            self.MARKERS["URGENT_CARE_CARD"]: "urgent",
            self.MARKERS["IMMEDIATE_CARE_CARD"]: "immediate",
        }
        card_type = type_map.get(marker_text, "primary")

        heading_level = self._parse_heading_level()

        # Get title
        title_para = self._get_next()
        title = title_para.text.strip() if title_para else "Important"

        # Collect body content
        body_parts = []
        while True:
            peeked = self._peek_next()
            if not peeked or self._is_marker(peeked):
                break
            if peeked == self.MARKERS["NO_VALUE"]:
                self._get_next()
                continue
            para = self._get_next()
            html = self._paragraph_to_html_with_lists(para)
            if html:
                body_parts.append(html)

        body_html = "".join(body_parts)

        return {
            "type": "care_card",
            "value": {
                "type": card_type,
                "heading_level": heading_level,
                "title": title,
                "body": [{"type": "richtext", "value": body_html}] if body_html else [],
            },
        }

    def _parse_aspect(self):
        """
        Parse aspect section start.
        Per requirements: skip aspect name, output summary as richtext.
        """
        # Skip aspect name value
        name_text = self._get_next_text()
        if name_text == self.MARKERS["NO_VALUE"]:
            name_text = None

        # Skip summary marker if present
        if self._peek_next() == self.MARKERS["ASPECT_SUMMARY"]:
            self._get_next()

        # Get summary value
        summary_para = self._get_next()
        if not summary_para:
            return None

        summary_text = summary_para.text.strip()
        if summary_text == self.MARKERS["NO_VALUE"] or not summary_text:
            return None

        # Return summary as richtext
        return self._paragraph_to_html_block(summary_para)

    def _parse_heading_section(self):
        """Parse heading section."""
        heading_para = self._get_next()
        if not heading_para:
            return None

        heading_text = heading_para.text.strip()
        if heading_text == self.MARKERS["NO_VALUE"] or not heading_text:
            return None

        return {"type": "heading", "value": heading_text}

    def _parse_search_description(self):
        """
        Parse search description for the Promote tab.

        Also extracts the title from the paragraph immediately before this marker.
        This stores metadata, not content blocks.
        """
        # The paragraph before this marker is the title
        # Look backwards to find the first non-empty paragraph
        if self.current_index > 0:
            for i in range(self.current_index - 1, -1, -1):
                prev_text = self.paragraphs[i].text.strip()
                if prev_text and prev_text != self.MARKERS["NO_VALUE"]:
                    self.title = prev_text
                    break

        # Get the search description (next paragraph)
        desc_para = self._get_next()
        if desc_para:
            desc_text = desc_para.text.strip()
            if desc_text and desc_text != self.MARKERS["NO_VALUE"]:
                self.search_description = desc_text
        return None  # Don't create a block

    def _parse_lead_paragraph(self):
        """
        Parse lead paragraph content as rich text.

        Format:
        Lead paragraph
        <content to be rendered as rich text>
        """
        content_parts = []

        while True:
            peeked = self._peek_next()
            if not peeked or self._is_section_marker(peeked):
                break
            if peeked == self.MARKERS["NO_VALUE"]:
                self._get_next()
                continue

            para = self._get_next()
            html = self._paragraph_to_html_with_lists(para)
            if html:
                content_parts.append(html)

        if content_parts:
            return {"type": "html", "value": "".join(content_parts)}
        return None
