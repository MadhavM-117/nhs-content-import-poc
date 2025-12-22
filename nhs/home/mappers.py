from wagtail_content_import.mappers.converters import (
    ImageConverter,
    RichTextConverter,
    TextConverter,
)
from wagtail_content_import.mappers.streamfield import StreamFieldMapper


class NHSContentMapper(StreamFieldMapper):
    """
    Maps imported Word document content to NHS StreamField blocks.

    - html/paragraph content -> richtext block
    - headings -> heading block
    - images -> image block
    """

    html = RichTextConverter("richtext")
    heading = TextConverter("heading")
    image = ImageConverter("image")
