import tempfile
from pathlib import Path

from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings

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

    def test_seeded_content_resolves_to_real_photographs(self):
        for category in ServiceCategory.objects.all():
            resolved = art.category_img(category)
            self.assertIn("images/public/", resolved)
            self.assertTrue(resolved.endswith(".webp"))

        for service in Service.objects.all():
            resolved = art.service_img(service)
            self.assertIn("images/public/", resolved, service.name)
            self.assertTrue(resolved.endswith(".webp"), service.name)

        for profile in StaffProfile.objects.all():
            self.assertFalse(art.staff_img(profile))

        for item in GalleryItem.objects.all():
            self.assertIn("inspiration-", item.image.name)
            self.assertTrue(art.is_stock_gallery(item))
            self.assertIn("/media/gallery/inspiration-", art.gallery_img(item))

    def test_unknown_items_use_their_category_photo_without_stock_staff_portraits(self):
        category = ServiceCategory.objects.get(name="Skin Care")
        service = Service.objects.create(category=category, name="Brand New Thing", description="x", price=1, duration_minutes=30)
        self.assertIn("images/public/skin-treatment.webp", art.service_img(service))

        profile = StaffProfile.objects.create(name="Someone New", title="t")
        self.assertFalse(art.staff_img(profile))
        self.assertIn("images/public/hero-portrait.webp", art.art("nothing/here"))

    def test_staff_portraits_require_an_explicitly_curated_static_photo(self):
        profile = StaffProfile.objects.first()
        profile.photo = "staff/Shobana_mam1.jpeg"
        profile.save()
        self.assertFalse(art.staff_img(profile))

        with tempfile.TemporaryDirectory() as tmp:
            photo_dir = Path(tmp) / "images" / "staff"
            photo_dir.mkdir(parents=True)
            (photo_dir / "dhanya-q.webp").write_bytes(b"webp")
            with override_settings(STATICFILES_DIRS=[tmp, *settings.STATICFILES_DIRS]):
                approved_profile = StaffProfile.objects.get(name="Dhanya Q.")
                self.assertIn("staff/dhanya-q.webp", art.staff_img(approved_profile))

    def test_legacy_seeded_files_are_ignored_but_real_uploads_win(self):
        category = ServiceCategory.objects.get(name="Skin Care")
        category.image = "categories/cat-skin-care.jpg"
        category.save()
        self.assertIn("images/public/skin-treatment.webp", art.category_img(category))

        service = Service.objects.first()
        service.image = "services/svc-1.jpg"
        service.save()
        self.assertIn("images/public/", art.service_img(service))

        profile = StaffProfile.objects.first()
        profile.photo = "staff/staff-1.jpg"
        profile.save()
        self.assertFalse(art.staff_img(profile))

        item = GalleryItem.objects.first()
        item.image = "gallery/gal-1_Ofxgm44.jpg"
        item.before_image = "gallery/before/gal-1-before_sZr5hte.jpg"
        item.save()
        self.assertTrue(art.is_stock_gallery(item))
        self.assertFalse(art.has_gallery_before(item))
        self.assertIn("images/public/", art.gallery_img(item))
        self.assertEqual(art.gallery_img(item, before=True), "")

        service.image = SimpleUploadedFile("mine.jpg", b"x", content_type="image/jpeg")
        service.save()
        self.assertEqual(art.service_img(service), service.image.url)

    def test_dropped_in_photo_beats_curated_stock_fallback(self):
        service = Service.objects.get(name="Lip Blush")
        with tempfile.TemporaryDirectory() as tmp:
            photo_dir = Path(tmp) / "images" / "services"
            photo_dir.mkdir(parents=True)
            (photo_dir / "lip-blush.jpg").write_bytes(b"jpg")
            with override_settings(STATICFILES_DIRS=[tmp, *settings.STATICFILES_DIRS]):
                self.assertIn("services/lip-blush.jpg", art.service_img(service))
        art._cache.clear()
        self.assertIn("images/public/pmu-detail.webp", art.service_img(service))

    def test_public_pages_render_photographs_and_no_svg_illustrations(self):
        home = self.client.get("/").content.decode()
        about = self.client.get("/about/").content.decode()
        services = self.client.get("/services/").content.decode()
        gallery = self.client.get("/gallery/").content.decode()

        for photo in ("hero-portrait.webp", "skin-treatment.webp", "hair-service.webp"):
            self.assertIn(photo, home)
        self.assertIn("academy-training.webp", about)
        self.assertIn("images/public/", services)
        self.assertIn("Stock inspiration", gallery)
        self.assertIn("not as DQ client results", gallery)
        self.assertNotIn('class="person-img"', home)
        for html in (home, about, services, gallery):
            self.assertNotIn(".svg", html)


class UseStaticArtCommandTests(TestCase):
    def test_clears_only_seeded_names(self):
        category = ServiceCategory.objects.create(name="X", image="categories/cat-x.jpg")
        keep = ServiceCategory.objects.create(name="Y", image="categories/my-own.jpg")
        call_command("use_static_art", "--dry-run", verbosity=0)
        category.refresh_from_db()
        self.assertTrue(category.image)
        call_command("use_static_art", verbosity=0)
        category.refresh_from_db()
        keep.refresh_from_db()
        self.assertFalse(category.image)
        self.assertEqual(keep.image.name, "categories/my-own.jpg")
