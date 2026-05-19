from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils import timezone


class PublishableModel(models.Model):
    is_published = models.BooleanField(_("is published"), default=False)
    published_at = models.DateTimeField(_("published at"), null=True, blank=True)

    
    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        if self.is_published and not self.published_at:
            self.published_at = timezone.now()
        super().save(*args, **kwargs)    
    
    @property
    def is_live(self):
        now = timezone.now()
        return self.is_published and (self.published_at is None or self.published_at <= now)