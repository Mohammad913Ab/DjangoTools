from django.utils.text import slugify

import time
import json


def retry(func, attempts=3, delay=1):
    for attempt in range(attempts):
        try:
            return func()
        except Exception:
            if attempt == attempts - 1:
                raise
            time.sleep(delay)


def unique_slug(instance, value, slug_field="slug"):
    slug = slugify(value)
    model = instance.__class__

    qs = model.objects.filter(**{f"{slug_field}__startswith": slug})

    if instance.pk:
        qs = qs.exclude(pk=instance.pk)

    counter = 1
    unique_slug = slug

    while qs.filter(**{slug_field: unique_slug}).exists():
        unique_slug = f"{slug}-{counter}"
        counter += 1

    return unique_slug


def truncate(value: str, length=50):
    if len(value) <= length:
        return value

    return value[:length] + "..."


def pretty_json(data):
    return json.dumps(data, indent=2, ensure_ascii=False)


def merge_dicts(a, b):
    result = a.copy()
    result.update(b)
    return result


def flatten(items):
    for item in items:
        if isinstance(item, (list, tuple, set)):
            yield from flatten(item)
        else:
            yield item


def save_update(instance, **fields):
    for key, value in fields.items():
        setattr(instance, key, value)

    instance.save(update_fields=list(fields.keys()))
