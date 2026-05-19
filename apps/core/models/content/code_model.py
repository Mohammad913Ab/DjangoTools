from django.db import models
from django.utils.translation import gettext_lazy as _ 

class CodeModel(models.Model):
    code = models.CharField(_("code"), max_length=50, unique=True)

    class Meta:
        abstract = True
