from django import template

register = template.Library()


@register.simple_tag
def query_transform(request, **kwargs):
    """
    Transform query string by adding or updating parameters.
    
    Updates the current GET query parameters with new values and returns
    the encoded query string. Useful for pagination, filtering, and sorting.
    
    Args:
        request: The HTTP request object containing GET parameters.
        **kwargs: Key-value pairs to add or update in the query string.
    
    Returns:
        URL-encoded query string.
    
    Example:
        In template: {% query_transform request page=2 sort=name %}
        Output: page=2&sort=name&existing_param=value
    """
    query = request.GET.copy()
    for k, v in kwargs.items():
        query[k] = v
    return query.urlencode()
