from django.db import models
from django.utils.translation import gettext_lazy as _


class CodeModel(models.Model):
    """Abstract mixin that adds a unique short ``code`` identifier to a model.

    Useful for models that need a human-readable, system-level code
    (e.g. currency codes, country codes, SKUs) alongside their primary key.

    Attributes:
        code (CharField): Unique short code, max 50 characters.

    Example:
        >>> class Currency(BaseModel, CodeModel):
        ...     name = models.CharField(max_length=100)
        ...
        >>> Currency(code="USD", name="US Dollar").code
        'USD'
    """

    code = models.CharField(_("code"), max_length=50, unique=True)

    class Meta:
        abstract = True
