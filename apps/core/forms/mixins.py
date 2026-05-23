from django.utils.translation import gettext_lazy as _


class RequestFormMixin:
    """Pops ``request`` from kwargs and exposes it as ``self.request``.

    Example:
        class CheckoutForm(RequestFormMixin, BaseModelForm):
            def clean_address(self):
                if not self.request.user.is_verified:
                    raise forms.ValidationError(_("Verify your account first."))

        form = CheckoutForm(request.POST, request=request)
    """

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop("request", None)
        super().__init__(*args, **kwargs)


class UniqueFieldsMixin:
    """Field-level uniqueness validation driven by ``unique_fields`` list.

    Attaches errors directly to the offending field. Excludes the current
    instance on update to avoid false positives.

    Attributes:
        unique_fields (list): Field names to check for uniqueness.

    Example:
        class CategoryForm(UniqueFieldsMixin, BaseModelForm):
            unique_fields = ["slug", "code"]

            class Meta:
                model = Category
                fields = ["name", "slug", "code"]
    """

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