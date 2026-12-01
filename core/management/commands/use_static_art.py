"""Clear demo-generated images so the site shows the static artwork (or real photos) instead.

    python manage.py use_static_art --dry-run     # show what would change
    python manage.py use_static_art               # clear them

Only fields whose file name matches what seed_demo used to generate (categories/cat-*, services/svc-*,
staff/staff-*) are cleared. Anything an admin uploaded under another name is left alone. No files are deleted from disk.
"""
from django.core.management.base import BaseCommand

from services.models import Service, ServiceCategory
from staff.models import StaffProfile

TARGETS = ((ServiceCategory, "image", "categories/cat-"), (Service, "image", "services/svc-"), (StaffProfile, "photo", "staff/staff-"))


class Command(BaseCommand):
    help = "Clear seeded placeholder images so the static SVG artwork is used."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, *a, dry_run=False, **kw):
        total = 0
        for model, field, prefix in TARGETS:
            qs = model.objects.filter(**{f"{field}__startswith": prefix})
            n = qs.count()
            total += n
            self.stdout.write(f"{model.__name__}: {n} seeded {field} value(s)")
            if n and not dry_run:
                qs.update(**{field: ""})
        self.stdout.write(self.style.SUCCESS(("Would clear" if dry_run else "Cleared") + f" {total} value(s)."))
