from wagtail import blocks
from wagtail.images.blocks import ImageChooserBlock

from wagtailnhsukfrontend.blocks import (
    ActionLinkBlock,
    BasePromoBlock,
    CardBasicBlock,
    CardGroupBlock,
    CareCardBlock,
    DetailsBlock,
    DoBlock,
    DontBlock,
    ExpanderBlock,
    ExpanderGroupBlock,
    ImageBlock as NHSFrontendImageBlock,
    InsetTextBlock,
    SummaryListBlock,
    WarningCalloutBlock,
)


class HeadingBlock(blocks.CharBlock):
    """Simple heading block for imported content"""

    class Meta:
        icon = "title"
        template = "home/blocks/heading_block.html"


class RichTextBlock(blocks.RichTextBlock):
    """Rich text block for imported content"""

    class Meta:
        icon = "doc-full"
        template = "home/blocks/richtext_block.html"


class ImageBlock(ImageChooserBlock):
    """Image block for imported content"""

    class Meta:
        icon = "image"
        template = "home/blocks/image_block.html"


class NHSStreamBlock(blocks.StreamBlock):
    """StreamBlock containing all NHS frontend blocks plus content import blocks"""

    # Content import blocks (for Word document import)
    heading = HeadingBlock()
    richtext = RichTextBlock()
    image = ImageBlock()

    # NHS Frontend blocks
    action_link = ActionLinkBlock()
    warning_callout = WarningCalloutBlock()
    inset_text = InsetTextBlock()
    details = DetailsBlock()
    expander = ExpanderBlock()
    expander_group = ExpanderGroupBlock()
    card = CardBasicBlock()
    card_group = CardGroupBlock()
    do = DoBlock()
    dont = DontBlock()
    care_card = CareCardBlock()
    nhs_image = NHSFrontendImageBlock()
    promo = BasePromoBlock()
    summary_list = SummaryListBlock()

    class Meta:
        icon = "list-ul"
