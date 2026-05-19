from django.db import models
from django.utils.translation import gettext_lazy as _ 


class NotesModel(models.Model):
    notes = models.TextField(_("notes"), blank=True)

    class Meta:
        abstract = True
