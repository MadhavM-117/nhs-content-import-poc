from wagtail.admin.panels import FieldPanel
from wagtail.fields import StreamField
from wagtail.models import Page
from wagtail_content_import.models import ContentImportMixin

from .blocks import NHSStreamBlock
from .mappers import NHSContentMapper


class HomePage(Page):
    """
    Home page model - serves as the root of the site.
    """

    max_count = 1

    class Meta:
        verbose_name = "Home Page"


class ContentPage(ContentImportMixin, Page):
    """
    Content page with NHS StreamField blocks.

    Supports importing content from Word documents via wagtail-content-import.
    The imported content is mapped to StreamField blocks using NHSContentMapper.
    """

    body = StreamField(NHSStreamBlock(), blank=True, use_json_field=True)

    # Content import configuration
    mapper_class = NHSContentMapper

    content_panels = Page.content_panels + [
        FieldPanel("body"),
    ]

    class Meta:
        verbose_name = "Content Page"

    def update_from_import(self, parsed_doc, user):
        """Override to also set search_description from parsed document."""
        super().update_from_import(parsed_doc, user)
        # Set search description for Promote tab
        if parsed_doc.get("search_description"):
            self.search_description = parsed_doc["search_description"]
