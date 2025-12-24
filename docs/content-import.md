# NHS Content Import System

This document explains the custom content import system for NHS Word documents. The system parses Word documents with text markers and converts them into Wagtail StreamField blocks.

## Overview

The NHS content import system enables editors to import Word documents (.docx) directly into Wagtail pages. Unlike standard Word import systems that rely on heading styles, this system uses **text markers** within Normal-styled paragraphs to identify content structure.

This approach allows NHS content editors to structure documents using simple text labels without requiring knowledge of Word formatting features.

## Architecture

The import system follows a three-tier architecture:

```
Word Document (.docx)
        │
        ▼
    [Parser]           ← NHSDocxParser extracts text, markers, images
        │
        ▼
 Intermediate Format   ← Dict with "type" and "value" keys
        │
        ▼
    [Mapper]           ← NHSContentMapper routes elements to converters
        │
        ▼
  [Converters]         ← Transform intermediate elements to block data
        │
        ▼
 StreamField Blocks    ← Wagtail page content
```

### Key Files

| File | Purpose |
|------|---------|
| `nhs/home/parsers.py` | Custom document parser (NHSDocxParser) |
| `nhs/home/mappers.py` | Maps intermediate elements to converters |
| `nhs/home/converters.py` | Transforms elements to StreamField blocks |
| `nhs/home/models.py` | ContentPage model with import support |
| `nhs/home/blocks.py` | StreamField block definitions |

## Word Document Format

The parser recognizes specific text markers to identify content structure and block types.

### Structure Markers

| Marker | Purpose |
|--------|---------|
| `Heading` | Followed by heading text for the page |
| `Content` | Followed by body content (consolidated into rich text) |
| `Lead paragraph` | Introductory paragraph (rendered as rich text) |
| `Aspect name` | Section identifier (skipped during import) |
| `Aspect summary (up to 150 characters)` | Section summary (rendered as rich text) |

### Page Metadata Markers

| Marker | Purpose |
|--------|---------|
| `Search description (Promote tab)` | SEO meta description for the page |

The paragraph immediately before the "Search description" marker is used as the page title.

### NHS Block Markers

| Marker | Block Type | Description |
|--------|------------|-------------|
| `[Do don't list]` | Do/Don't List | List of do's or don'ts with checkmarks |
| `[Inset text]` | Inset Text | Highlighted content block |
| `[Non-urgent care card]` | Care Card (primary) | Advice for non-urgent situations |
| `[Urgent care card]` | Care Card (urgent) | Advice for urgent situations |
| `[Immediate care card]` | Care Card (immediate) | Emergency instructions |

### Heading Level Markers

These markers modify the heading level for Do/Don't lists and Care cards:

| Marker | Level |
|--------|-------|
| `[H2]` | Heading level 2 |
| `[H3]` | Heading level 3 (default) |
| `[H4]` | Heading level 4 |

### Image Markers

| Marker | Purpose |
|--------|---------|
| `[Alt text]` | Alt text for the preceding image |
| `[Caption]` | Caption for the image |

### Special Values

| Value | Meaning |
|-------|---------|
| `-` | No value / skip this field |

## Document Structure Examples

### Basic Page Structure

```
Page Title Here
Search description (Promote tab)
A brief description for search engines.

Lead paragraph
This is the introductory paragraph that appears at the top of the page.

Heading
Section Heading

Content
This is the main body content. Multiple paragraphs will be
consolidated into a single rich text block.

Lists ending with a colon will be detected automatically:
First item
Second item
Third item
```

### Do/Don't List

```
[Do don't list]
[H3]
Do
Take your medication as prescribed
Rest when you feel tired
Drink plenty of fluids

[Do don't list]
[H3]
Don't
Skip doses of medication
Ignore worsening symptoms
Drink alcohol while taking this medication
```

### Inset Text

```
[Inset text]
Important information that should stand out from the rest of the content.
This can include multiple paragraphs.
```

### Care Cards

```
[Non-urgent care card]
[H3]
Contact your GP if:
Your symptoms don't improve after 2 weeks
You have a high temperature
You're worried about your symptoms

[Urgent care card]
[H3]
Get urgent help if:
You have severe chest pain
You're struggling to breathe
You feel confused or drowsy

[Immediate care card]
[H3]
Call 999 if:
You're having difficulty breathing
You have severe chest pain
You've collapsed or fainted
```

### Images with Alt Text and Caption

```
[Image embedded in paragraph above]
[Alt text]
A diagram showing the pancreas and surrounding organs
[Caption]
Figure 1: Location of the pancreas
```

## Parser Features

### Hyperlink Preservation

Links in Word documents are preserved as `<a>` tags in the output HTML.

### Formatting Preservation

- **Bold** text is preserved as `<b>` tags
- *Italic* text is preserved as `<em>` tags

### List Detection

The parser automatically detects list patterns:
- Paragraphs ending with `:` trigger list detection
- Following short paragraphs (< 150 characters) become list items
- Lists are rendered as `<ul><li>` elements

### Content Consolidation

Multiple paragraphs under a "Content" marker are consolidated into fewer rich text blocks, reducing visual clutter in the Wagtail editor.

### Image Extraction

Embedded images are extracted from the Word document and imported into Wagtail's image library with:
- Alt text (from `[Alt text]` marker)
- Caption (from `[Caption]` marker)
- Original filename preserved

## Block Types

The system supports these StreamField blocks:

### Content Import Blocks

| Block | Description |
|-------|-------------|
| `heading` | Simple text heading |
| `richtext` | Rich text content (HTML) |
| `image` | Standard image block |

### NHS Frontend Blocks

| Block | Description |
|-------|-------------|
| `do` | Do list with green checkmarks |
| `dont` | Don't list with red crosses |
| `inset_text` | Highlighted text panel |
| `care_card` | Care instruction card (primary/urgent/immediate) |
| `nhs_image` | NHS image with alt text and caption |
| `action_link` | Call-to-action link |
| `warning_callout` | Warning message panel |
| `details` | Expandable details component |
| `expander` | Single expander |
| `expander_group` | Group of expanders |
| `card` | Basic card component |
| `card_group` | Group of cards |
| `promo` | Promotional block |
| `summary_list` | Key-value summary list |

## Import Workflow

1. **Upload**: Editor clicks "Import" button on ContentPage and selects a .docx file
2. **Parse**: NHSDocxParser processes the document, recognizing markers and extracting content
3. **Map**: NHSContentMapper routes intermediate elements to appropriate converters
4. **Convert**: Converters transform elements into StreamField block data
5. **Populate**: ContentPage receives the blocks and metadata (title, search description)
6. **Review**: Editor reviews imported content in Wagtail admin
7. **Publish**: Editor publishes the page

## Configuration

The parser and mapper are configured in Django settings:

```python
# nhs/settings/base.py
WAGTAILCONTENTIMPORT_DEFAULT_MAPPER = "nhs.home.mappers.NHSContentMapper"
WAGTAILCONTENTIMPORT_DOCX_PARSER = "nhs.home.parsers.NHSDocxParser"
```

## Dependencies

- `wagtail-content-import` - Base import framework
- `wagtail-nhsuk-frontend` - NHS UK Design System blocks
- `python-docx` - DOCX file parsing

## Extending the System

### Adding a New Marker

1. Add the marker constant to `MARKERS` in `parsers.py`
2. Add to `SECTION_MARKERS` if it should break content consolidation
3. Add handler in `_parse_element()` method
4. Create a `_parse_<marker_name>()` method
5. If needed, create a converter in `converters.py`
6. Register the converter in `mappers.py`

### Adding a New Block Type

1. Import or define the block in `blocks.py`
2. Add to `NHSStreamBlock`
3. Create a converter in `converters.py` if custom transformation is needed
4. Register in `mappers.py`
5. Create a template in `templates/home/blocks/` if needed
