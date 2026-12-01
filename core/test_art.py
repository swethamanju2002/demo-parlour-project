import tempfile
from pathlib import Path

from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.conf import settings

from core.templatetags import art
from gallery.models import GalleryItem
from services.models import Service, ServiceCategory
from staff.models import StaffProfile


class ArtTagTests(TestCase):
    def setUp(self):
        art._cache.clear()
        self.addCleanup(art._cache.clear)

    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", verbosity=0)

    def test_seed_leaves_category_service_staff_images_empty(self):
        self.assertFalse(any(c.image for c in ServiceCategory.objects.all()))
        self.assertFalse(any(s.image for s in Service.objects.all()))
        self.assertFalse(any(p.photo for p in StaffProfile.objects.all()))

    def test_every_seeded_item_has_its_own_artwork_not_the_generic_fallback(self):
        generic = art.static(art.FALLBACK)
        for c in ServiceCategory.objects.all():
            self.assertNotEqual(art.category_img(c), generic, c.name)
        for s in Service.objects.all():
            self.assertIn(f"services/{s.slug}.svg", art.service_img(s), s.name)
        for p in StaffProfile.objects.all():
            self.assertIn(f"staff/{art.slugify(p.name)}.svg", art.staff_img(p), p.name)
        for g in GalleryItem.objects.all():
            self.assertTrue(art.gallery_img(g).endswith(".jpg") or "gallery/" in art.gallery_img(g))

    def test_unknown_items_fall_back_to_category_or_default(self):
        cat = ServiceCategory.objects.get(name="Skin Care")
        svc = Service.objects.create(category=cat, name="Brand New Thing", description="x", price=1, duration_minutes=30)
        self.assertIn("categories/skin-care.svg", art.service_img(svc))
        p = StaffProfile.objects.create(name="Someone New", title="t")
        self.assertIn("staff/default.svg", art.staff_img(p))
        self.assertIn("ui/placeholder.svg", art.art("nothing/here"))

    def test_uploaded_image_beats_everything(self):
        s = Service.objects.first()
        s.image = SimpleUploadedFile("mine.jpg", b"x", content_type="image/jpeg")
        s.save()
        self.assertEqual(art.service_img(s), s.image.url)

    def test_dropped_in_photo_beats_the_svg_placeholder(self):
        s = Service.objects.get(name="Lip Blush")
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "images" / "services").mkdir(parents=True)
            (Path(tmp) / "images" / "services" / "lip-blush.jpg").write_bytes(b"jpg")
            with override_settings(STATICFILES_DIRS=[tmp, *settings.STATICFILES_DIRS]):
                self.assertIn("services/lip-blush.jpg", art.service_img(s))
        art._cache.clear()                      # the photo is gone again, so the placeholder returns
        self.assertIn("services/lip-blush.svg", art.service_img(s))

    def test_public_pages_render_with_artwork(self):
        home = self.client.get("/").content.decode()
        self.assertIn("images/public/hero-portrait.jpg", home)
        self.assertIn("images/services/", home)
        self.assertIn("images/staff/dhanya-q.svg", home)
        about = self.client.get("/about/").content.decode()
        self.assertIn("images/academy/hero.svg", about)
        self.assertIn("images/staff/priya-s.svg", about)
        self.assertIn("images/services/professional-makeup-course.svg", self.client.get("/services/").content.decode())


class UseStaticArtCommandTests(TestCase):
    def test_clears_only_seeded_names(self):
        cat = ServiceCategory.objects.create(name="X", image="categories/cat-x.jpg")
        keep = ServiceCategory.objects.create(name="Y", image="categories/my-own.jpg")
        call_command("use_static_art", "--dry-run", verbosity=0)
        cat.refresh_from_db()
        self.assertTrue(cat.image)
        call_command("use_static_art", verbosity=0)
        cat.refresh_from_db(); keep.refresh_from_db()
        self.assertFalse(cat.image)
        self.assertEqual(keep.image.name, "categories/my-own.jpg")
