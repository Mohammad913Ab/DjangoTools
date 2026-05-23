"""
Public API for the ``core.views`` package.

Re-exports all base views and mixins so callers can import directly
from the package root instead of the submodules::

    from core.views import BaseFilterListView, OwnerRequiredMixin

Modules:
    base: Pre-configured generic CBV bases (list, detail, create, update, delete).
    mixins: Reusable behavioral mixins (messaging, ownership, soft-delete, etc.).
"""


from .base import (
    BaseListView,
    BaseFilterListView,
    BaseDetailView,
    BaseCreateView,
    BaseUpdateView,
    BaseDeleteView,
    BaseSoftDeleteView,
)
from .mixins import (
    MessageMixin,
    OwnerRequiredMixin,
    OwnerAssignMixin,
    SoftDeleteViewMixin,
    SetFormRequestMixin,
)

__all__ = [
    # Base views
    "BaseListView",
    "BaseFilterListView",
    "BaseDetailView",
    "BaseCreateView",
    "BaseUpdateView",
    "BaseDeleteView",
    "BaseSoftDeleteView",
    # Mixins
    "MessageMixin",
    "OwnerRequiredMixin",
    "OwnerAssignMixin",
    "SoftDeleteViewMixin",
    "SetFormRequestMixin",
]
