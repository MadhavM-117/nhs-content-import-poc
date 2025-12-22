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
    subpage_types = ["home.ContentPage"]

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

    parent_page_types = ["home.HomePage", "home.ContentPage"]
    subpage_types = ["home.ContentPage"]

    class Meta:
        verbose_name = "Content Page"
