from django.db import models
from django.db.models import Q
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


class ActiveModel(models.Model):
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
        return self.status == self.Status.ACTIVE


class ActiveExpiredModel(ActiveModel):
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
        if self.status == self.Status.ACTIVE and not self.active_from:
            self.active_from = timezone.now()

        super().save(*args, **kwargs)

    @property
    def is_active(self):
        now = timezone.now()

        if self.status != self.Status.ACTIVE:
            return False

        if self.active_from and self.active_from > now:
            return False

        if self.active_to and self.active_to <= now:
            return False

        return True
