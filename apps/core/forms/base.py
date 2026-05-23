from django import forms


class BaseModelForm(forms.ModelForm):
    """ModelForm that applies ``form-control`` CSS class to all widgets.

    Example:
        class ProductForm(BaseModelForm):
            class Meta:
                model = Product
                fields = ["name", "price"]
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
