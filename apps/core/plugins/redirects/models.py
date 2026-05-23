from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.exceptions import ValidationError
from django.core.validators import URLValidator

from ...models.base import TimeStampedModel
from ...models.lifecycle import ActiveExpiredModel

class Redirect(
    ActiveExpiredModel,
    TimeStampedModel
):
    """
    URL redirect model for handling permanent and temporary redirects.

    Supports both relative paths (/slug/) and full URLs (https://example.com/slug/)
    for both old_path and new_path fields.

    Attributes:
        old_path (str): The path or full URL to redirect from.
        new_path (str): The path or full URL to redirect to.
        redirect_type (int): Type of redirect, either 301 or 302.
        hit_count (int): Number of times this redirect has been triggered.

    Examples:
        Create a redirect using relative paths:
            >>> Redirect.objects.create(
            ...     old_path='/old-page/',
            ...     new_path='/new-page/',
            ...     redirect_type=Redirect.RedirectType.PERMANENT,
            ... )

        Create a redirect using full URLs:
            >>> Redirect.objects.create(
            ...     old_path='https://old.example.com/page/',
            ...     new_path='https://new.example.com/page/',
            ...     redirect_type=Redirect.RedirectType.TEMPORARY,
            ... )

        Create a cross-type redirect (path to full URL):
            >>> Redirect.objects.create(
            ...     old_path='/shop/',
            ...     new_path='https://shop.example.com/',
            ...     redirect_type=Redirect.RedirectType.PERMANENT,
            ... )
    """

    class RedirectType(models.IntegerChoices):
        PERMANENT = 301, _("Permanent (301)")
        TEMPORARY = 302, _("Temporary (302)")

    old_path = models.CharField(
        _("old path"),
        max_length=2000,
        db_index=True,
        unique=True,
        help_text=_("Path (/old-page/) or full URL (https://example.com/old-page/)"),
    )

    new_path = models.CharField(
        _("new path"),
        max_length=2000,
        help_text=_("Path (/new-page/) or full URL (https://example.com/new-page/)"),
    )

    redirect_type = models.IntegerField(
        _("redirect type"),
        choices=RedirectType.choices,
        default=RedirectType.PERMANENT,
    )

    hit_count = models.PositiveIntegerField(
        _("hit count"),
        default=0,
        editable=False,
        help_text=_("Number of times this redirect has been triggered"),
    )

    class Meta:
        verbose_name = _("redirect")
        verbose_name_plural = _("redirects")
        indexes = [
            models.Index(fields=["old_path", "status"]),
        ]

    def __str__(self):
        return f"{self.old_path} → {self.new_path}"

    @staticmethod
    def _is_full_url(value):
        """
        Check whether a value is a full URL.

        Args:
            value (str): The value to check.

        Returns:
            bool: True if value starts with http:// or https://.

        Examples:
            >>> Redirect._is_full_url('https://example.com/')
            True
            >>> Redirect._is_full_url('/slug/')
            False
        """
        return value.startswith("http://") or value.startswith("https://")

    @staticmethod
    def _normalize_path(value):
        """
        Normalize a relative path to ensure it starts with a slash.

        Args:
            value (str): The path to normalize.

        Returns:
            str: Normalized path starting with /.

        Examples:
            >>> Redirect._normalize_path('slug/')
            '/slug/'
            >>> Redirect._normalize_path('/slug/')
            '/slug/'
        """
        if not value.startswith("/"):
            return f"/{value}"
        return value

    def clean(self):
        """
        Validate and normalize redirect paths.

        Raises:
            ValidationError: If old_path and new_path resolve to the same value,
                or if a full URL fails URL validation.

        Examples:
            >>> redirect = Redirect(old_path='/same/', new_path='/same/')
            >>> redirect.clean()  # raises ValidationError
        """
        url_validator = URLValidator()

        if self._is_full_url(self.old_path):
            url_validator(self.old_path)
        else:
            self.old_path = self._normalize_path(self.old_path)

        if self._is_full_url(self.new_path):
            url_validator(self.new_path)
        else:
            self.new_path = self._normalize_path(self.new_path)

        if self.old_path == self.new_path:
            raise ValidationError(_("Old path and new path cannot be the same."))

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def increment_hit_count(self):
        """
        Increment the hit count using F() to avoid race conditions.

        Examples:
            >>> redirect.increment_hit_count()
        """
        from django.db.models import F

        self.__class__.objects.filter(pk=self.pk).update(hit_count=F("hit_count") + 1)
