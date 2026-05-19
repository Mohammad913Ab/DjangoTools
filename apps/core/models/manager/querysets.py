from django.db import models
from django.http import Http404
from django.db.models.functions import Random
from django.utils.translation import gettext_lazy as _


class BaseQuerySet(models.QuerySet):
    def pluck(self, field):
        return list(self.values_list(field, flat=True))
    
    def get_or_none(self, **filters):
        try:
            return self.get(**filters)
        except self.model.DoesNotExist:
            return None

    def get_or_404(self, message=None, **filters):
        try:
            return self.get(**filters)
        except self.model.DoesNotExist:
            raise Http404(message or _("Object not found."))
    
    def latest_first(self, field="id"):
        return self.order_by(f"-{field}")

    def oldest_first(self, field="id"):
        return self.order_by(field)

    def random(self, count):
        if not count:
            return self.order_by(Random())
        return self.order_by(Random())[:count]

    def related(self, *fields):
        return self.select_related(*fields)

    def prefetched(self, *fields):
        return self.prefetch_related(*fields)
