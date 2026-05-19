from django.utils.translation import gettext_lazy as _


class RequestFormMixin:
    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop("request", None)
        super().__init__(*args, **kwargs)
        
        
class UniqueFieldsMixin:
    unique_fields = []
    unique_message = _("{field} already exists.")
    
    def clean(self):
        cleaned_data = super().clean()
        model = self._meta.model
        for field in self.unique_fields:
            value = cleaned_data.get(field)
            if not value:
                continue
            qs = model.objects.filter(**{field: value})
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                message = self.unique_message.format(
                    field=model._meta.get_field(field).verbose_name.capitalize()
                )
                self.add_error(field, message)
        return cleaned_data