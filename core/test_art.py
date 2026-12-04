import tempfile
from pathlib import Path

from django.conf import settings
from django.contrib.auth import authenticate
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.files.storage import default_storage
from django.core.management import call_command
from django.test import TestCase, override_settings

from core.templatetags import art
from bookings.models import Booking
from gallery.models import GalleryItem
from offers.models import Offer
from services.models import Service, ServiceCategory
from staff.models import StaffProfile


class ArtTagTests(TestCase):
    def setUp(self):
        art._cache.clear()
        self.addCleanup(art._cache.clear)

    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", verbosity=0)

    def test_seed_populates_admin_image_fields_with_demo_photos(self):
        self.assertTrue(all(c.image.name.startswith("demo/") for c in ServiceCategory.objects.all()))
        self.assertTrue(all(s.image.name.startswith("demo/") for s in Service.objects.all()))
        self.assertTrue(all(p.photo.name.startswith("demo/") for p in StaffProfile.objects.all()))
        self.assertTrue(all(o.banner.name.startswith("demo/") for o in Offer.objects.all()))

    def test_seed_creates_login_ready_demo_admin_and_customer_bookings(self):
        admin = authenticate(username="admin_demo", password="DQAdmin#2026")
        self.assertIsNotNone(admin)
        self.assertTrue(admin.is_salon_admin)
        self.assertGreater(Booking.objects.filter(customer__username="demo_customer").count(), 0)

    def test_seed_preserves_a_real_uploaded_service_image(self):
        service = Service.objects.get(name="Signature Hydra Facial")
        service.image = "services/salon-approved.webp"
        service.save()

        call_command("seed_demo", verbosity=0)

        service.refresh_from_db()
        self.assertEqual(service.image.name, "services/salon-approved.webp")

    def test_seeded_content_resolves_to_real_photographs(self):
        image_fields = [
            *(category.image for category in ServiceCategory.objects.all()),
            *(service.image for service in Service.objects.all()),
            *(profile.photo for profile in StaffProfile.objects.all()),
            *(item.image for item in GalleryItem.objects.all()),
            *(offer.banner for offer in Offer.objects.all()),
        ]
        self.assertTrue(all(default_storage.exists(image.name) for image in image_fields))

        for category in ServiceCategory.objects.all():
            resolved = art.category_img(category)
            self.assertIn("/media/demo/", resolved)
            self.assertTrue(resolved.endswith(".webp"))

        services = list(Service.objects.all())
        resolved_services = set()
        for service in services:
            resolved = art.service_img(service)
            self.assertIn("/media/demo/", resolved, service.name)
            self.assertTrue(resolved.endswith(".webp"), service.name)
            resolved_services.add(resolved)
        self.assertEqual(len(resolved_services), len(services), "Each seeded service should have its own photo.")

        for profile in StaffProfile.objects.all():
            self.assertIn("/media/demo/", art.staff_img(profile))

        for item in GalleryItem.objects.all():
            self.assertTrue(item.image.name.startswith("demo/"))
            self.assertTrue(art.is_stock_gallery(item))
            self.assertEqual(item.image.url, art.gallery_img(item))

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
        self.assertIn("/media/demo/service-lip.webp", art.service_img(service))

    def test_public_pages_render_photographs_and_no_svg_illustrations(self):
        home = self.client.get("/").content.decode()
        about = self.client.get("/about/").content.decode()
        services = self.client.get("/services/").content.decode()
        gallery = self.client.get("/gallery/").content.decode()
        offers = self.client.get("/offers/").content.decode()
        contact = self.client.get("/contact/").content.decode()

        for photo in ("hero-portrait.webp", "service-hydra.webp", "skin-glow.webp"):
            self.assertIn(photo, home)
        self.assertIn("Demo portrait", home)
        self.assertIn("hero-glow-stamp", home)
        self.assertIn("academy-training.webp", about)
        self.assertIn("Demo portrait", about)
        self.assertIn("/media/demo/service-", services)
        self.assertIn("Demo stock", gallery)
        self.assertIn("not as DQ client results", gallery)
        self.assertIn("Demo photo", services)
        self.assertIn("offer-photo", offers)
        self.assertIn("media/demo/offer-", offers)
        for html in (about, services, gallery, offers, contact):
            self.assertIn("page-head-visual", html)
        for html in (about, services, gallery, offers):
            self.assertIn("Demo stock inspiration", html)
        self.assertIn("Demo interior · not our premises", contact)
        for html in (home, about, services, gallery, offers, contact):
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
