from django.db import models
from django.utils.translation import gettext_lazy as _

from ...utils import unique_slug


class TitleModel(models.Model):
    """Abstract mixin that adds a required ``title`` field.

    Serves as the base for all title-bearing content mixins in this module.

    Attributes:
        title (CharField): Human-readable title, max 255 characters.

    Example:
        >>> class Article(BaseModel, TitleModel):
        ...     pass
        ...
        >>> Article(title="My First Post").title
        'My First Post'
    """

    title = models.CharField(
        _("title"),
        max_length=255,
    )

    class Meta:
        abstract = True


class TitleDescriptionModel(TitleModel):
    """Abstract mixin that pairs a ``title`` with a long-form ``description``.

    Inherits from ``TitleModel`` so both fields are available on the
    concrete model.

    Attributes:
        title (CharField): Inherited from ``TitleModel``.
        description (TextField): Required long-form description with no
            length limit.

    Example:
        >>> class Course(BaseModel, TitleDescriptionModel):
        ...     pass
        ...
        >>> c = Course(title="Django 101", description="Intro course.")
        >>> c.description
        'Intro course.'
    """

    description = models.TextField(_("description"))

    class Meta:
        abstract = True


class TitleSlugModel(TitleModel):
    """Abstract mixin that adds a unique, auto-generated ``slug`` to a model.

    If ``slug`` is not provided on save, it is derived from ``title`` via
    ``unique_slug()`` which guarantees uniqueness across the table.

    Attributes:
        title (CharField): Inherited from ``TitleModel``.
        slug (SlugField): URL-safe identifier, max 255 characters.
            Auto-populated from ``title`` if left blank. Supports Unicode.

    Example:
        >>> class Tag(BaseModel, TitleSlugModel):
        ...     pass
        ...
        >>> tag = Tag(title="Django Tips")
        >>> tag.save()
        >>> tag.slug
        'django-tips'
    """

    slug = models.SlugField(
        _("slug"),
        max_length=255,
        unique=True,
        blank=True,
        allow_unicode=True,
    )

    def save(self, *args, **kwargs):
        """Auto-populate ``slug`` from ``title`` before persisting.

        If ``slug`` is already set, it is left unchanged so manual slugs
        are respected.

        Args:
            *args: Positional arguments forwarded to ``TitleModel.save()``.
            **kwargs: Keyword arguments forwarded to ``TitleModel.save()``.
        """
        if not self.slug:
            self.slug = unique_slug(self, self.title)
        super().save(*args, **kwargs)

    class Meta:
        abstract = True


class TitleSlugDescriptionModel(TitleSlugModel, TitleDescriptionModel):
    """Abstract mixin combining title, auto-slug, and description fields.

    Composes ``TitleSlugModel`` and ``TitleDescriptionModel`` via multiple
    inheritance. MRO ensures ``slug`` auto-generation from ``TitleSlugModel``
    is preserved.

    Attributes:
        title (CharField): Inherited from ``TitleModel``.
        slug (SlugField): Auto-generated from ``title``, inherited from
            ``TitleSlugModel``.
        description (TextField): Inherited from ``TitleDescriptionModel``.

    Example:
        >>> class BlogPost(BaseModel, TitleSlugDescriptionModel):
        ...     pass
        ...
        >>> post = BlogPost(title="Hello World", description="First post.")
        >>> post.save()
        >>> post.slug
        'hello-world'
    """

    class Meta:
        abstract = True
