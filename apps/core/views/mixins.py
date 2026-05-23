# core/views/mixins.py
"""View mixins for Django class-based views.

Provides reusable behavioral mixins for common view concerns: flash
messaging, ownership enforcement, owner assignment, soft deletion,
and form request injection. These are designed to be composed with
Django's generic CBVs or the base views in ``core.views.base``.

Typical usage example::

    class CommentUpdateView(OwnerRequiredMixin, MessageMixin, UpdateView):
        model = Comment
        fields = ["body"]
        success_message = _("Comment updated.")

    class PostCreateView(OwnerAssignMixin, MessageMixin, CreateView):
        model = Post
        fields = ["title", "body"]
        owner_field = "author"
"""

from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db.models import Q


class MessageMixin:
    """Adds flash messages for form submission and deletion outcomes.

    On a valid form submission, displays ``success_message`` as a Django
    success message. On an invalid submission, iterates over all form
    errors and displays each as an error message. On deletion, displays
    ``success_message`` as well.

    Attributes:
        success_message (str | None): Message to display on success.
            Set to ``None`` to suppress the success message.

    Example::

        class ArticleUpdateView(MessageMixin, UpdateView):
            model = Article
            fields = ["title", "body"]
            success_message = _("Article saved.")
    """

    success_message = None

    def form_valid(self, form):
        """Handle a valid form submission and show a success message.

        Args:
            form: The validated Django form instance.

        Returns:
            HttpResponse: The response from the parent ``form_valid`` call.
        """
        response = super().form_valid(form)
        if self.success_message:
            messages.success(self.request, self.success_message)
        return response

    def form_invalid(self, form):
        """Handle an invalid form submission and show per-field error messages.

        Iterates over all fields in ``form.errors`` and adds each error
        message individually to Django's message framework.

        Args:
            form: The invalid Django form instance.

        Returns:
            HttpResponse: The response from the parent ``form_invalid`` call.
        """
        response = super().form_invalid(form)
        errors = form.errors.get_json_data()
        for field in errors.values():
            for error in field:
                messages.error(self.request, error["message"])
        return response

    def delete(self, request, *args, **kwargs):
        """Handle object deletion and show a success message.

        Args:
            request (HttpRequest): The current HTTP request.
            *args: Positional arguments passed to the parent ``delete``.
            **kwargs: Keyword arguments passed to the parent ``delete``.

        Returns:
            HttpResponse: The response from the parent ``delete`` call.
        """
        response = super().delete(request, *args, **kwargs)
        if self.success_message:
            messages.success(self.request, self.success_message)
        return response


class OwnerRequiredMixin:
    """Restricts view access to the object's owner.

    Compares ``obj.owner`` against ``request.user`` before dispatching.
    Raises ``PermissionDenied`` (HTTP 403) if they do not match.

    This mixin calls ``get_object()`` during ``dispatch``, which means
    it incurs an extra database query before the view logic runs. Place
    it before other mixins in the MRO to enforce the check early.

    Example::

        class PostDeleteView(OwnerRequiredMixin, DeleteView):
            model = Post
            success_url = reverse_lazy("post-list")

        # A user who does not own the post receives a 403 response.
    """

    def dispatch(self, request, *args, **kwargs):
        """Check ownership before dispatching the request.

        Args:
            request (HttpRequest): The current HTTP request.
            *args: Positional arguments forwarded to the parent ``dispatch``.
            **kwargs: Keyword arguments forwarded to the parent ``dispatch``.

        Returns:
            HttpResponse: The response from the parent ``dispatch`` call.

        Raises:
            PermissionDenied: If ``request.user`` is not the object's owner.
        """
        obj = self.get_object()

        if obj.owner != request.user:
            raise PermissionDenied

        return super().dispatch(request, *args, **kwargs)


class OwnerAssignMixin:
    """Automatically assigns the current user as the object's owner on creation.

    Sets the configured owner field on the form instance before saving,
    so the view does not need to handle this manually.

    Attributes:
        owner_field (str): Name of the model field to assign the user to.
            Defaults to ``"owner"``.

    Example::

        class PostCreateView(OwnerAssignMixin, CreateView):
            model = Post
            fields = ["title", "body"]
            owner_field = "author"

        # post.author is set to request.user automatically on save.
    """

    owner_field = "owner"

    def form_valid(self, form):
        """Assign the current user to the owner field before saving.

        Args:
            form: The validated Django form instance.

        Returns:
            HttpResponse: The response from the parent ``form_valid`` call.
        """
        if hasattr(form.instance, self.owner_field):
            setattr(form.instance, self.owner_field, self.request.user)
        return super().form_valid(form)


class SoftDeleteViewMixin:
    """Replaces hard deletion with a soft delete by setting a boolean flag.

    If the object has the configured ``soft_delete_field``, sets it to
    ``True`` and saves only that field. Falls back to a real ``delete()``
    call if the field is absent on the model.

    Attributes:
        soft_delete_field (str): Name of the boolean field used to mark
            an object as deleted. Defaults to ``"is_deleted"``.

    Example::

        class ArticleDeleteView(SoftDeleteViewMixin, DeleteView):
            model = Article
            success_url = reverse_lazy("article-list")

        # Sets article.is_deleted = True instead of issuing DELETE SQL.
        # The record remains in the database and can be recovered.
    """

    soft_delete_field = "is_deleted"

    def delete(self, request, *args, **kwargs):
        """Soft-delete the object or fall back to a hard delete.

        Args:
            request (HttpRequest): The current HTTP request.
            *args: Positional arguments (unused, forwarded for compatibility).
            **kwargs: Keyword arguments (unused, forwarded for compatibility).

        Returns:
            HttpResponseRedirect: Redirect to ``get_success_url()``.
        """
        self.object = self.get_object()
        if hasattr(self.object, self.soft_delete_field):
            setattr(self.object, self.soft_delete_field, True)
            self.object.save(update_fields=[self.soft_delete_field])
        else:
            self.object.delete()
        return self.get_success_url_response()

    def get_success_url_response(self):
        """Build a redirect response to the success URL.

        Returns:
            HttpResponseRedirect: Redirect to the URL returned by
            ``get_success_url()``.
        """
        from django.http import HttpResponseRedirect
        return HttpResponseRedirect(self.get_success_url())


class SetFormRequestMixin:
    """Injects the current HTTP request into form kwargs.

    Makes ``request`` available inside a form's ``__init__`` method,
    which is useful for forms that need to perform request-aware
    validation or filtering (e.g., filtering choices by the current user).

    Example::

        class ContactForm(forms.Form):
            def __init__(self, *args, **kwargs):
                self.request = kwargs.pop("request", None)
                super().__init__(*args, **kwargs)

        class ContactView(SetFormRequestMixin, FormView):
            form_class = ContactForm
            template_name = "contact.html"
    """

    def get_form_kwargs(self):
        """Add ``request`` to the form's keyword arguments.

        Returns:
            dict: Form kwargs with ``"request"`` added.
        """
        kwargs = super().get_form_kwargs()
        kwargs["request"] = self.request
        return kwargs
