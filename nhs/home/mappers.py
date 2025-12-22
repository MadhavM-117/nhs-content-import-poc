from wagtail_content_import.mappers.converters import (
    ImageConverter,
    RichTextConverter,
    TextConverter,
)
from wagtail_content_import.mappers.streamfield import StreamFieldMapper

from .converters import (
    CareCardConverter,
    DoListConverter,
    DontListConverter,
    InsetTextConverter,
    NHSImageConverter,
)


class NHSContentMapper(StreamFieldMapper):
    """
    Maps imported Word document content to NHS StreamField blocks.

    Supports both standard content import types and NHS-specific block types:
    - html/paragraph content -> richtext block
    - headings -> heading block
    - images -> image block
    - do_list -> do block (DoBlock)
    - dont_list -> dont block (DontBlock)
    - inset_text -> inset_text block (InsetTextBlock)
    - care_card -> care_card block (CareCardBlock)
    - nhs_image -> nhs_image block (NHS ImageBlock with alt/caption)
    """

    # Standard converters
    html = RichTextConverter("richtext")
    heading = TextConverter("heading")
    image = ImageConverter("image")

    # NHS-specific converters
    do_list = DoListConverter("do")
    dont_list = DontListConverter("dont")
    inset_text = InsetTextConverter("inset_text")
    care_card = CareCardConverter("care_card")
    nhs_image = NHSImageConverter("nhs_image")
