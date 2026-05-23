from django.db import models
from django.utils.translation import gettext_lazy as _


class NotesModel(models.Model):
    """Abstract mixin that adds a free-text ``notes`` field to any model.

    Intended to be composed with other abstract base models when a model
    needs an optional, unstructured annotation field.

    Attributes:
        notes (TextField): Optional free-text notes. Defaults to an empty
            string (``blank=True``).

    Example:
        >>> class Product(BaseModel, NotesModel):
        ...     name = models.CharField(max_length=100)
        ...
        >>> p = Product(name="Widget", notes="Needs review")
        >>> p.notes
        'Needs review'
    """

    notes = models.TextField(_("notes"), blank=True)

    class Meta:
        abstract = True
