"""Template tags that choose uploaded photos first, then curated stock photography.

    {% load art %}
    {% service_img s as src %}  {% category_img c as src %}  {% staff_img p as src %}
    {% gallery_img g as src %}  {% art "academy/hero" as src %}
"""
import re

from django import template
from django.conf import settings
from django.contrib.staticfiles import finders
from django.contrib.staticfiles.storage import staticfiles_storage
from django.templatetags.static import static
from django.utils.text import slugify

register = template.Library()
EXTS = ("webp", "jpg", "jpeg", "png")
FALLBACK = "images/public/hero-portrait.webp"

PHOTO_FALLBACKS = {
    "categories/skin-care": "public/skin-treatment",
    "categories/hair-care": "public/hair-service",
    "categories/pmu": "public/pmu-detail",
    "categories/bridal-makeup": "public/bridal-beauty",
    "categories/academy": "public/academy-training",
    "gallery/hair": "public/hair-service",
    "gallery/skin": "public/skin-treatment",
    "gallery/bridal": "public/bridal-beauty",
    "gallery/pmu": "public/pmu-detail",
    "academy/hero": "public/academy-training",
    "academy/classroom": "public/academy-training",
    "academy/certificate": "public/academy-training",
    "academy/course-makeup": "public/academy-training",
    "academy/course-hair": "public/hair-service",
    "academy/course-skin": "public/skin-treatment",
    "academy/course-bridal": "public/bridal-beauty",
    "public/about-story": "public/salon-interior",
    "public/salon-interior": "public/salon-interior",
    "ui/placeholder": "public/hero-portrait",
    "ui/map-placeholder": "public/salon-interior",
}

_SEEDED_CATEGORY = re.compile(r"categories/cat-[^/]+\.jpg")
_SEEDED_SERVICE = re.compile(r"services/svc-[^/]+\.jpg")
_SEEDED_STAFF = re.compile(r"staff/staff-\d+\.jpg")
_SEEDED_GALLERY = re.compile(r"gallery/gal-\d+(?:_[^/]+)?\.jpg")
_SEEDED_BEFORE = re.compile(r"gallery/before/gal-\d+-before(?:_[^/]+)?\.jpg")
_cache = {}


def _is_seeded_file(field, pattern):
    return bool(field and pattern.fullmatch(field.name))


def _exists(rel):
    if settings.DEBUG:                      # no caching in development: a freshly dropped photo shows on refresh
        return bool(finders.find(rel))
    if rel in _cache:                       # only "found" is remembered, so a photo added later appears without a restart
        return True
    found = staticfiles_storage.exists(rel) or bool(finders.find(rel))
    if found:
        _cache[rel] = True
    return found


def _resolve_photo(*paths):
    seen = set()
    for path in paths:
        if not path or path.endswith("/"):
            continue
        candidates = (path, PHOTO_FALLBACKS.get(path))
        for candidate in candidates:
            if not candidate or candidate in seen:
                continue
            seen.add(candidate)
            for ext in EXTS:
                rel = f"images/{candidate}.{ext}"
                if _exists(rel):
                    return static(rel)
    return None


def resolve(*paths):
    """Resolve a real uploaded/static photo, falling back to a curated stock photo."""
    return _resolve_photo(*paths) or static(FALLBACK)


@register.simple_tag
def art(path, *fallbacks):
    return resolve(path, *fallbacks)


@register.simple_tag
def service_img(service):
    if service.image and not _is_seeded_file(service.image, _SEEDED_SERVICE):
        if not service.image.name.startswith("demo/"):
            return service.image.url
        curated = _resolve_photo(f"services/{service.slug}")
        return curated or service.image.url
    return resolve(f"services/{service.slug}", f"categories/{service.category.slug}")


@register.simple_tag
def category_img(category):
    if category.image and not _is_seeded_file(category.image, _SEEDED_CATEGORY):
        return category.image.url
    return resolve(f"categories/{category.slug}")


@register.simple_tag
def staff_img(profile):
    curated = _resolve_photo(f"staff/{slugify(profile.name)}")
    if curated:
        return curated
    if profile.photo and profile.photo.name.startswith("demo/"):
        return profile.photo.url
    return None


@register.simple_tag
def gallery_img(item, before=False):
    field = item.before_image if before else item.image
    if before and _is_seeded_file(field, _SEEDED_BEFORE):
        return ""
    if not before and _is_seeded_file(field, _SEEDED_GALLERY):
        field = None
    if field:
        return field.url
    if before:
        return ""
    return resolve(f"gallery/{item.category.slug}", f"categories/{item.category.slug}")


@register.filter
def is_stock_gallery(item):
    name = item.image.name if item.image else ""
    return (
        not name
        or name.startswith("demo/")
        or _SEEDED_GALLERY.fullmatch(name)
        or name.startswith("gallery/inspiration-")
    )


@register.filter
def has_gallery_before(item):
    return bool(item.before_image) and not _SEEDED_BEFORE.fullmatch(item.before_image.name)


@register.filter
def is_demo_photo(image):
    if not image:
        return False
    name = getattr(image, "name", "") or (image if isinstance(image, str) else "")
    return name.startswith("demo/") or "/images/demo/" in name or "/media/demo/" in name
