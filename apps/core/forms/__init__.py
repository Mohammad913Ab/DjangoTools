"""Form base classes and mixins.

    BaseModelForm:      Auto-applies ``form-control`` to all widgets.
    RequestFormMixin:   Injects ``request`` as ``self.request``.
    UniqueFieldsMixin:  Field-level uniqueness via ``unique_fields``.

Example:
    class ArticleForm(RequestFormMixin, UniqueFieldsMixin, BaseModelForm):
        unique_fields = ["slug"]

        class Meta:
            model = Article
            fields = ["title", "slug", "body"]
"""

from .base import BaseModelForm
from .mixins import RequestFormMixin, UniqueFieldsMixin

__all__ = ["BaseModelForm", "RequestFormMixin", "UniqueFieldsMixin"]
