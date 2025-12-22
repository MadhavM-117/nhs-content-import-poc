"""
Custom converters for NHS content blocks.

These converters transform intermediate elements from NHSDocxParser
into StreamField-compatible block tuples.
"""

from django.core.files.base import ContentFile
from django.utils.functional import cached_property
from wagtail.admin.rich_text.converters.contentstate import ContentstateConverter
from wagtail.images import get_image_model
from wagtail.rich_text import RichText
from wagtail.rich_text import features as feature_registry
from wagtail_content_import.mappers.converters import BaseConverter


class NHSBaseConverter(BaseConverter):
    """Base class for NHS converters with shared HTML cleaning logic."""

    @cached_property
    def contentstate_converter(self):
        """Get the contentstate converter for cleaning HTML."""
        features = feature_registry.get_default_features()
        return ContentstateConverter(features=features)

    def clean_html(self, html):
        """Clean HTML through contentstate converter for consistency."""
        if not html:
            return ""
        return self.contentstate_converter.to_database_format(
            self.contentstate_converter.from_database_format(html)
        )


class DoListConverter(NHSBaseConverter):
    """
    Converts do_list intermediate elements to DoBlock format.

    Input: {"type": "do_list", "value": {"heading_level": 3, "items": ["<p>item1</p>", ...]}}
    Output: ("do", {"heading_level": 3, "label": "", "do": [RichText(...), ...]})
    """

    def __init__(self, block_name="do"):
        super().__init__(block_name)

    def __call__(self, element, **kwargs):
        value = element["value"]
        items = [RichText(self.clean_html(item)) for item in value.get("items", [])]

        return (
            self.block_name,
            {
                "heading_level": value.get("heading_level", 3),
                "label": "",  # Use default "Do" label
                "do": items,
            },
        )


class DontListConverter(NHSBaseConverter):
    """
    Converts dont_list intermediate elements to DontBlock format.

    Input: {"type": "dont_list", "value": {"heading_level": 3, "items": ["<p>item1</p>", ...]}}
    Output: ("dont", {"heading_level": 3, "label": "", "dont": [RichText(...), ...]})
    """

    def __init__(self, block_name="dont"):
        super().__init__(block_name)

    def __call__(self, element, **kwargs):
        value = element["value"]
        items = [RichText(self.clean_html(item)) for item in value.get("items", [])]

        return (
            self.block_name,
            {
                "heading_level": value.get("heading_level", 3),
                "label": "",  # Use default "Don't" label
                "dont": items,
            },
        )


class InsetTextConverter(NHSBaseConverter):
    """
    Converts inset_text intermediate elements to InsetTextBlock format.

    Input: {"type": "inset_text", "value": {"body": "<p>content</p>"}}
    Output: ("inset_text", {"body": RichText(...)})
    """

    def __init__(self, block_name="inset_text"):
        super().__init__(block_name)

    def __call__(self, element, **kwargs):
        value = element["value"]
        body_html = value.get("body", "")

        return (
            self.block_name,
            {
                "body": RichText(self.clean_html(body_html)),
            },
        )


class CareCardConverter(NHSBaseConverter):
    """
    Converts care_card intermediate elements to CareCardBlock format.

    Input: {"type": "care_card", "value": {
        "type": "primary|urgent|immediate",
        "heading_level": 3,
        "title": "Card Title",
        "body": [{"type": "richtext", "value": "..."}]
    }}
    Output: ("care_card", {"type": "primary", "heading_level": 3, "title": "...", "body": [...]})
    """

    def __init__(self, block_name="care_card"):
        super().__init__(block_name)

    def __call__(self, element, **kwargs):
        value = element["value"]

        # Convert body blocks to StreamField format
        body_blocks = []
        for body_element in value.get("body", []):
            if body_element["type"] == "richtext":
                cleaned_html = self.clean_html(body_element["value"])
                body_blocks.append(("richtext", RichText(cleaned_html)))

        return (
            self.block_name,
            {
                "type": value.get("type", "primary"),
                "heading_level": value.get("heading_level", 3),
                "title": value.get("title", "Important"),
                "body": body_blocks,
            },
        )


class NHSImageConverter(BaseConverter):
    """
    Converts nhs_image intermediate elements to NHS ImageBlock format.

    Input: {"type": "nhs_image", "value": {
        "image_data": {"content": bytes, "content_type": str, "filename": str},
        "alt_text": str,
        "caption": str
    }}
    Output: ("nhs_image", {"content_image": Image, "alt_text": str, "caption": str})
    """

    def __init__(self, block_name="nhs_image"):
        super().__init__(block_name)

    def __call__(self, element, user=None, **kwargs):
        value = element["value"]
        image_data = value.get("image_data")

        if not image_data:
            return None

        # Import image to Wagtail
        Image = get_image_model()
        image = Image(
            title=value.get("alt_text") or "Imported image",
            uploaded_by_user=user,
        )
        image.file = ContentFile(
            image_data["content"],
            name=image_data["filename"],
        )

        # Set file size
        image.file_size = image.file.size

        # Set file hash
        image.file.seek(0)
        try:
            image._set_file_hash(image.file.read())
        except TypeError:
            # Argumentless version for newer Wagtail
            image._set_file_hash()
        image.file.seek(0)

        image.save()

        return (
            self.block_name,
            {
                "content_image": image,
                "alt_text": value.get("alt_text", ""),
                "caption": value.get("caption", ""),
            },
        )
