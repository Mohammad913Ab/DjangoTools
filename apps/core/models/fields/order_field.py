from django.db import models
from django.core.exceptions import ObjectDoesNotExist

from typing import List

class OrderField(models.PositiveIntegerField):
    """Auto-incrementing order field with optional grouping by other fields.

    Attributes:
        for_fields (List[str]): Field names to group the ordering by.

    Example:
        class Lesson(models.Model):
            course = models.ForeignKey(Course, on_delete=models.CASCADE)
            title = models.CharField(max_length=100)
            order = OrderField(for_fields=['course'])

            class Meta:
                ordering = ['order']
    """

    def __init__(self, for_fields: List[str] = None, *args, **kwargs):
        self.for_fields = for_fields
        super().__init__(*args, **kwargs)
        
    def pre_save(self, model_instance, add):
        if getattr(model_instance, self.attname) is None:
            try:
                qs = self.model.objects.all()
                if self.for_fields:
                    query = {field: getattr(model_instance, field) for field in self.for_fields}
                    qs = qs.filter(**query)
                last_item = qs.latest(self.attname)
                value = int(getattr(last_item, self.attname)) + 1
            except ObjectDoesNotExist:
                value = 0                
            setattr(model_instance, self.attname, value)
            return value
        else:
            return super().pre_save(model_instance, add)