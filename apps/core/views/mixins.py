from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db.models import Q

class MessageMixin:
    success_message = None

    def form_valid(self, form):
        response = super().form_valid(form)
        if self.success_message:
            messages.success(self.request, self.success_message)
        return response

    def form_invalid(self, form):
        response = super().form_invalid(form)
        errors = form.errors.get_json_data()
        for field in errors.values():
            for error in field:
                messages.error(self.request, error["message"])
        return response

    def delete(self, request, *args, **kwargs):
        response = super().delete(request, *args, **kwargs)
        if self.success_message:
            messages.success(self.request, self.success_message)
        return response
    
    
class OwnerRequiredMixin:

    def dispatch(self, request, *args, **kwargs):
        obj = self.get_object()

        if obj.owner != request.user:
            raise PermissionDenied

        return super().dispatch(request, *args, **kwargs)
    
    
class OwnerAssignMixin:
    owner_field = "owner"
    def form_valid(self, form):
        if hasattr(form.instance, self.owner_field):
            setattr(form.instance, self.owner_field, self.request.user)
        return super().form_valid(form)
    
class SoftDeleteViewMixin:
    soft_delete_field = "is_deleted"
    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        if hasattr(self.object, self.soft_delete_field):
            setattr(self.object, self.soft_delete_field, True)
            self.object.save(update_fields=[self.soft_delete_field])
        else:
            self.object.delete()
        return self.get_success_url_response()

    def get_success_url_response(self):
        from django.http import HttpResponseRedirect
        return HttpResponseRedirect(self.get_success_url())


class SetFormRequestMixin:
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["request"] = self.request
        return kwargs

