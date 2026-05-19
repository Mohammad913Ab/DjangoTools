from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.http import Http404
from django.utils.translation import gettext_lazy as _

from .mixins import (
    MessageMixin,
    SoftDeleteViewMixin,
    SetFormRequestViewMixin,
    SetFormRequestViewMixin,
    FilterMixin
)


class BaseListView(ListView):

    paginate_by = 20
    
    filters = ["active", "published", "alive"]

    def get_queryset(self):

        qs = super().get_queryset()

        for f in self.filters:
            if hasattr(qs, f):
                qs = getattr(qs, f)()

        return qs


class BaseFilterListView(
    FilterMixin,
    BaseListView
):
    def get_queryset(self):
        queryset = super().get_queryset()
        return self.filter_queryset(queryset)


class BaseDetailView(DetailView):

    filters = ["active", "published", "alive"]
    
    def get_queryset(self):

        qs = super().get_queryset()

        for f in self.filters:
            if hasattr(qs, f):
                qs = getattr(qs, f)()
                if not qs:
                    raise Http404

        return qs
    
    
class BaseCreateView(
    MessageMixin,
    SetFormRequestViewMixin,
    CreateView
):
    success_message = _("Item was successfully created.")
    
    
class BaseUpdateView(
    MessageMixin,
    SetFormRequestViewMixin,
    UpdateView
):
    success_message = _("Changes were successfully saved.")


class BaseDeleteView(
    MessageMixin,
    SoftDeleteViewMixin,
    DeleteView
):
    success_message = _("Item was successfully deleted.")