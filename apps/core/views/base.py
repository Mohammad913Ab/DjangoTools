# core/views/base.py
"""Base view classes for Django CRUD operations.

This module provides a set of pre-configured base views that combine
Django's generic class-based views with filtering, relation optimization,
soft deletion, and user messaging. Subclass these instead of Django's
built-in generics to get consistent behavior across the project.

Typical usage example::

    class ProductListView(BaseFilterListView):
        model = Product
        template_name = "products/list.html"
        search_fields = ["name", "description"]
        ordering_fields = ["price", "created_at"]
        select_related_fields = ["category"]
        prefetch_related_fields = ["tags"]

    class ProductDetailView(BaseDetailView):
        model = Product
        template_name = "products/detail.html"

    class ProductCreateView(BaseCreateView):
        model = Product
        fields = ["name", "price", "category"]
        success_url = reverse_lazy("product-list")

    class ProductUpdateView(BaseUpdateView):
        model = Product
        fields = ["name", "price"]
        success_url = reverse_lazy("product-list")

    class ProductDeleteView(BaseDeleteView):
        model = Product
        success_url = reverse_lazy("product-list")
"""

from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.http import Http404
from django.utils.translation import gettext_lazy as _

from ..filters.mixins import FilterMixin, RelatedMixin
from .mixins import (
    MessageMixin,
    SoftDeleteViewMixin,
    SetFormRequestViewMixin,
)


class BaseListView(RelatedMixin, ListView):
    """Paginated list view with queryset scoping and relation optimization.

    Applies a configurable chain of named queryset methods (e.g. ``active``,
    ``published``) before rendering. Also applies ``select_related`` and
    ``prefetch_related`` via ``RelatedMixin`` to reduce query count.

    Attributes:
        paginate_by (int): Number of items per page. Defaults to ``20``.
        select_related_fields (list[str]): FK/OneToOne fields for
            ``select_related``. Inherited from ``SelectRelatedMixin``.
        prefetch_related_fields (list[str]): M2M/reverse FK fields for
            ``prefetch_related``. Inherited from ``PrefetchRelatedMixin``.
        filters (list[str]): Names of queryset methods to call in order.
            Each method is called only if it exists on the queryset.
            Defaults to ``["active", "published", "alive"]``.

    Example::

        class ArticleListView(BaseListView):
            model = Article
            template_name = "articles/list.html"
            paginate_by = 10
            filters = ["published"]
            select_related_fields = ["author"]
            prefetch_related_fields = ["tags"]
    """

    paginate_by = 20
    filters = ["active", "published", "alive"]

    def get_queryset(self):
        """Build the queryset with relation optimization and scoping filters.

        Calls each method in ``filters`` on the queryset if it exists,
        then delegates relation optimization to ``RelatedMixin.filter_queryset``.

        Returns:
            QuerySet: Scoped and optimized queryset ready for pagination.
        """
        qs = super().get_queryset()

        for f in self.filters:
            if hasattr(qs, f):
                qs = getattr(qs, f)()

        return qs


class BaseFilterListView(FilterMixin, BaseListView):
    """List view with full filtering, ordering, search, and pagination.

    Extends ``BaseListView`` with all filter behaviors from ``FilterMixin``,
    including search, ordering, exact-match, range, boolean, multi-value,
    URL kwarg, and attribute filters.

    All ``FilterMixin`` attributes apply here. See ``FilterMixin`` for the
    full list of configurable class attributes.

    Example::

        class ProductListView(BaseFilterListView):
            model = Product
            template_name = "products/list.html"
            search_fields = ["name", "description"]
            ordering_fields = ["price", "created_at"]
            filterset_fields = ["category", "status"]
            range_filter_fields = ["price"]
            boolean_filter_fields = ["is_active"]
            select_related_fields = ["category"]
            use_distinct = True

        # GET /products/?search=shoe&price_min=20&ordering=-price&is_active=true
    """

    def get_queryset(self):
        """Build the queryset and apply all registered filters.

        Calls ``BaseListView.get_queryset`` for scoping and optimization,
        then passes the result through ``FilterMixin.filter_queryset``.

        Returns:
            QuerySet: Fully filtered, ordered, and optimized queryset.
        """
        queryset = super().get_queryset()
        return self.filter_queryset(queryset)


class BaseDetailView(DetailView):
    """Detail view with automatic queryset scoping and 404 handling.

    Applies the same ``filters`` chain as ``BaseListView``. If any filter
    method returns an empty queryset, a ``Http404`` is raised immediately,
    preventing further processing.

    Attributes:
        filters (list[str]): Names of queryset methods to call in order.
            Defaults to ``["active", "published", "alive"]``.

    Example::

        class ArticleDetailView(BaseDetailView):
            model = Article
            template_name = "articles/detail.html"
            filters = ["published"]

        # Accessing an unpublished article raises Http404 automatically.
    """

    filters = ["active", "published", "alive"]

    def get_queryset(self):
        """Build the queryset with scoping filters, raising 404 if empty.

        Iterates over ``filters`` and calls each method if it exists on
        the queryset. Raises ``Http404`` immediately if the queryset
        becomes empty after any filter step.

        Returns:
            QuerySet: Scoped queryset for the detail lookup.

        Raises:
            Http404: If any filter method returns an empty queryset.
        """
        qs = super().get_queryset()

        for f in self.filters:
            if hasattr(qs, f):
                qs = getattr(qs, f)()
                if not qs:
                    raise Http404

        return qs


class BaseCreateView(MessageMixin, SetFormRequestViewMixin, CreateView):
    """Create view with success/error flash messages and request injection.

    Combines Django's ``CreateView`` with:

    - ``MessageMixin``: shows a success message on valid submission and
      per-field error messages on invalid submission.
    - ``SetFormRequestViewMixin``: injects ``request`` into form kwargs,
      making it available inside the form's ``__init__``.

    Attributes:
        success_message (str): Message shown after successful creation.
            Defaults to ``"Item was successfully created."``.

    Example::

        class ProductCreateView(BaseCreateView):
            model = Product
            fields = ["name", "price", "category"]
            success_url = reverse_lazy("product-list")
            success_message = _("Product was created.")
    """

    success_message = _("Item was successfully created.")


class BaseUpdateView(MessageMixin, SetFormRequestViewMixin, UpdateView):
    """Update view with success/error flash messages and request injection.

    Combines Django's ``UpdateView`` with:

    - ``MessageMixin``: shows a success message on valid submission and
      per-field error messages on invalid submission.
    - ``SetFormRequestViewMixin``: injects ``request`` into form kwargs.

    Attributes:
        success_message (str): Message shown after a successful update.
            Defaults to ``"Changes were successfully saved."``.

    Example::

        class ProductUpdateView(BaseUpdateView):
            model = Product
            fields = ["name", "price"]
            success_url = reverse_lazy("product-list")
    """

    success_message = _("Changes were successfully saved.")


class BaseDeleteView(MessageMixin, DeleteView):
    """Delete view with a success flash message.

    Combines Django's ``DeleteView`` with ``MessageMixin`` to display
    a success message after permanent deletion.

    Attributes:
        success_message (str): Message shown after successful deletion.
            Defaults to ``"Item was successfully deleted."``.

    Example::

        class ProductDeleteView(BaseDeleteView):
            model = Product
            success_url = reverse_lazy("product-list")
    """

    success_message = _("Item was successfully deleted.")


class BaseSoftDeleteView(SoftDeleteViewMixin, BaseDeleteView):
    """Delete view that performs a soft delete instead of permanent removal.

    Extends ``BaseDeleteView`` with ``SoftDeleteViewMixin``, which marks
    the object as deleted by setting a boolean field (e.g. ``is_deleted=True``)
    rather than issuing a SQL ``DELETE``. Falls back to a hard delete if
    the field is absent on the model.

    Attributes:
        soft_delete_field (str): Field name used for soft deletion.
            Inherited from ``SoftDeleteViewMixin``. Defaults to
            ``"is_deleted"``.
        success_message (str): Inherited from ``BaseDeleteView``.
            Defaults to ``"Item was successfully deleted."``.

    Example::

        class ProductDeleteView(BaseSoftDeleteView):
            model = Product
            success_url = reverse_lazy("product-list")
            soft_delete_field = "deleted"

        # Sets product.deleted = True instead of issuing DELETE SQL.
    """

    pass
