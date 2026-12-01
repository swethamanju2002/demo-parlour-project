"""Template tags that choose an image: an uploaded file first, then a real photo dropped into
static/images/, then the generated SVG placeholder. See static/images/README.md.

    {% load art %}
    {% service_img s as src %}  {% category_img c as src %}  {% staff_img p as src %}
    {% gallery_img g as src %}  {% art "academy/hero" as src %}
"""
from django import template
from django.conf import settings
from django.contrib.staticfiles import finders
from django.contrib.staticfiles.storage import staticfiles_storage
from django.templatetags.static import static
from django.utils.text import slugify

register = template.Library()
EXTS = ("webp", "jpg", "jpeg", "png", "svg")   # photos listed before the svg placeholder, so a photo always wins
FALLBACK = "images/ui/placeholder.svg"
_cache = {}


def _exists(rel):
    if settings.DEBUG:                      # no caching in development: a freshly dropped photo shows on refresh
        return bool(finders.find(rel))
    if rel in _cache:                       # only "found" is remembered, so a photo added later appears without a restart
        return True
    found = staticfiles_storage.exists(rel) or bool(finders.find(rel))
    if found:
        _cache[rel] = True
    return found


def resolve(*paths):
    """paths like "services/lip-blush": first one that has a file wins."""
    for path in paths:
        if not path or path.endswith("/"):
            continue
        for ext in EXTS:
            rel = f"images/{path}.{ext}"
            if _exists(rel):
                return static(rel)
    return static(FALLBACK)


@register.simple_tag
def art(path, *fallbacks):
    return resolve(path, *fallbacks)


@register.simple_tag
def service_img(service):
    if service.image:
        return service.image.url
    return resolve(f"services/{service.slug}", f"categories/{service.category.slug}")


@register.simple_tag
def category_img(category):
    if category.image:
        return category.image.url
    return resolve(f"categories/{category.slug}")


@register.simple_tag
def staff_img(profile):
    if profile.photo:
        return profile.photo.url
    return resolve(f"staff/{slugify(profile.name)}", "staff/default")


@register.simple_tag
def gallery_img(item, before=False):
    field = item.before_image if before else item.image
    if field:
        return field.url
    return resolve("gallery/before" if before else f"gallery/{item.category.slug}")
