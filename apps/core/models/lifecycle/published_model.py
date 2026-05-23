from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


class PublishableModel(models.Model):
    """Abstract mixin that adds a publish/unpublish lifecycle to a model.

    Tracks both the boolean publish state and the exact moment publication
    occurred. ``published_at`` is auto-stamped on the first save where
    ``is_published`` becomes ``True``.

    Attributes:
        is_published: Boolean flag controlling visibility. Defaults to
            ``False`` (draft state).
        published_at: Datetime of first publication. ``NULL`` until the record
            is published. Never reset if the record is unpublished and
            re-published.

    Properties:
        is_live: ``True`` when published **and** ``published_at`` is in the
            past (or unset). Useful for scheduled publishing.

    Example:
        class Article(PublishableModel, UUIDModel):
            title = models.CharField(max_length=200)

        # Publish immediately
        article.is_published = True
        article.save()          # published_at auto-set to now

        # Schedule for the future
        article.is_published = True
        article.published_at = datetime(2026, 6, 1, tzinfo=timezone.utc)
        article.save()

        article.is_live         # False until 2026-06-01
        Article.objects.published()   # via PublishableQuerySetMixin
    """

    is_published = models.BooleanField(_("is published"), default=False)
    published_at = models.DateTimeField(_("published at"), null=True, blank=True)

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        """Auto-stamp ``published_at`` on first publish."""
        if self.is_published and not self.published_at:
            self.published_at = timezone.now()
        super().save(*args, **kwargs)

    @property
    def is_live(self):
        """Return ``True`` when published and the publish date has passed."""
        now = timezone.now()
        return self.is_published and (self.published_at is None or self.published_at <= now)
