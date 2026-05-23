from django.shortcuts import redirect
from django.utils.deprecation import MiddlewareMixin
from django.core.cache import cache

from apps.core.plugins.redirects.models import Redirect


class RedirectMiddleware(MiddlewareMixin):
    """
    Middleware to handle URL redirects defined in the Redirect model.

    Matches incoming requests against both relative paths and full URLs.
    Uses caching to avoid repeated database queries.

    Examples:
        Add to MIDDLEWARE in settings.py:
            MIDDLEWARE = [
                ...
                'apps.core.plugins.redirects.middleware.RedirectMiddleware',
            ]

        Matching behavior:
            - /old-page/ matches old_path='/old-page/'
            - https://shop.com/old/ matches old_path='https://shop.com/old/'
            - Falls through silently if no match is found
    """

    CACHE_KEY_PREFIX = "redirect:"
    CACHE_TIMEOUT = 300
    NO_MATCH = "NO_MATCH"

    def process_request(self, request):
        """
        Check the incoming request path against active redirects.

        Tries to match by full URL first, then by relative path.

        Args:
            request: Django HttpRequest object.

        Returns:
            HttpResponseRedirect if a match is found, None otherwise.
        """
        path = request.path_info
        full_url = request.build_absolute_uri(path)

        for lookup in (full_url, path):
            cache_key = f"{self.CACHE_KEY_PREFIX}{lookup}"
            cached = cache.get(cache_key)

            if cached == self.NO_MATCH:
                continue

            if cached:
                redirect_obj = cached
            else:
                redirect_obj = Redirect.objects.filter(
                    old_path=lookup,
                    status=Redirect.Status.ACTIVE,
                ).first()

                if redirect_obj and redirect_obj.is_active:
                    cache.set(cache_key, redirect_obj, self.CACHE_TIMEOUT)
                else:
                    cache.set(cache_key, self.NO_MATCH, self.CACHE_TIMEOUT)
                    continue

            if redirect_obj.is_active:
                redirect_obj.increment_hit_count()
                permanent = redirect_obj.redirect_type == Redirect.RedirectType.PERMANENT
                return redirect(redirect_obj.new_path, permanent=permanent)

        return None
