from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


class ActiveModel(models.Model):
    """Abstract mixin that adds a binary active/inactive status to a model.

    Uses an ``IntegerChoices`` enum so the status is stored efficiently and
    remains human-readable in the admin and API responses.

    Attributes:
        status: Integer field constrained to ``Status.ACTIVE`` (1) or
            ``Status.INACTIVE`` (0). Defaults to ``ACTIVE``.

    Properties:
        is_active: ``True`` when ``status == Status.ACTIVE``. Does **not**
            consider time-based expiry — use ``ActiveExpiredModel`` for that.

    Example:
        class Product(ActiveModel, UUIDModel):
            name = models.CharField(max_length=200)

        Product.objects.active()          # via ActiveQuerySetMixin
        product.is_active                 # True / False
        product.status = Product.Status.INACTIVE
    """

    class Status(models.IntegerChoices):
        INACTIVE = 0, _("Inactive")
        ACTIVE = 1, _("Active")

    status = models.IntegerField(
        _("status"),
        choices=Status.choices,
        default=Status.ACTIVE,
    )

    class Meta:
        abstract = True
        ordering = ("status",)

    @property
    def is_active(self):
        """Return ``True`` if status is ``ACTIVE``, ignoring time bounds."""
        return self.status == self.Status.ACTIVE


class ActiveExpiredModel(ActiveModel):
    """Extends ``ActiveModel`` with optional time-bounded activation windows.

    A record is considered active only when all three conditions hold:
    - ``status == Status.ACTIVE``
    - ``active_from`` is either unset or in the past
    - ``active_to`` is either unset or in the future

    On first save with ``status=ACTIVE`` and no ``active_from``, the field is
    automatically set to ``timezone.now()``.

    Attributes:
        active_from: Optional datetime when activation begins. Leave blank for
            immediate activation; auto-populated on first active save.
        active_to: Optional datetime when activation ends. Leave blank for
            indefinite activation.

    Properties:
        is_active: Time-aware check. Overrides ``ActiveModel.is_active``.

    Example:
        class Campaign(ActiveExpiredModel, UUIDModel):
            name = models.CharField(max_length=200)

        # Active for a fixed window
        Campaign.objects.create(
            name="Summer Sale",
            status=Campaign.Status.ACTIVE,
            active_to=datetime(2026, 9, 1, tzinfo=timezone.utc),
        )

        campaign.is_active   # True only within the window
        Campaign.objects.active()   # filters by status + time bounds
    """

    active_from = models.DateTimeField(
        _("active from"),
        blank=True,
        null=True,
        help_text=_("keep empty for immediate activation"),
    )

    active_to = models.DateTimeField(
        _("active to"),
        blank=True,
        null=True,
        help_text=_("keep empty for indefinite activation"),
    )

    class Meta:
        abstract = True
        ordering = (
            "status",
            "-active_from",
        )

    def save(self, *args, **kwargs):
        """Auto-populate ``active_from`` when activating for the first time."""
        if self.status == self.Status.ACTIVE and not self.active_from:
            self.active_from = timezone.now()
        super().save(*args, **kwargs)

    @property
    def is_active(self):
        """Return ``True`` only when status is ACTIVE and within the time window."""
        now = timezone.now()

        if self.status != self.Status.ACTIVE:
            return False

        if self.active_from and self.active_from > now:
            return False

        if self.active_to and self.active_to <= now:
            return False

        return True
