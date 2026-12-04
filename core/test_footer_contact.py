from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from core.models import BusinessHour, SiteSettings
from core.templatetags import site_info


class FooterTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", verbosity=0)

    def test_public_footer_has_brand_links_contact_and_hours(self):
        html = self.client.get(reverse("core:home")).content.decode()
        for needle in ('class="site-footer"', "Book your first visit", 'href="tel:+919360655255"', "wa.me/919360655255",
                       "Dillo Textile backside", 'aria-label="Explore"', 'aria-label="Services"', "Mon – Sat", "Sun", "Closed",
                       "Back to top", "Demonstration build"):
            self.assertIn(needle, html, needle)
        for cat in ("Skin Care", "Hair Care", "Bridal Makeup"):
            self.assertIn(f'>{cat}</a>', html)
        self.assertEqual(html.count('class="site-footer"'), 1)

    def test_hours_are_grouped(self):
        groups = site_info.footer_hours()
        self.assertEqual([(g["days"], g["label"]) for g in groups], [("Mon – Sat", "10:00 AM – 7:30 PM"), ("Sun", "Closed")])
        self.assertEqual(sum(g["today"] for g in groups), 1)

    def test_social_links_only_when_configured(self):
        self.assertNotIn("footer-social", self.client.get("/").content.decode())
        SiteSettings.objects.filter(pk=1).update(instagram_url="https://instagram.com/example", email="hello@example.com")
        html = self.client.get("/").content.decode()
        self.assertIn('aria-label="Instagram"', html)
        self.assertNotIn('aria-label="Facebook"', html)
        self.assertIn("mailto:hello@example.com", html)

    def test_customer_portal_and_admin_share_the_footer_without_the_sales_banner(self):
        customer = User.objects.get(username="demo_customer")
        self.client.force_login(customer)
        html = self.client.get(reverse("client:dashboard")).content.decode()
        self.assertIn('class="site-footer"', html)
        self.assertNotIn("Book your first visit", html)
        self.assertIn("My account", html.split('class="footer-bottom"')[1])
        self.client.force_login(User.objects.get(username="admin_demo"))
        html = self.client.get(reverse("admin_panel:dashboard")).content.decode()
        self.assertIn('class="site-footer"', html)
        self.assertNotIn("Book your first visit", html)

    def test_footer_survives_empty_hours_and_categories(self):
        BusinessHour.objects.all().delete()
        self.assertEqual(site_info.footer_hours(), [])
        self.assertEqual(self.client.get("/").status_code, 200)


class ContactPageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", verbosity=0)

    def test_tiles_form_hours_and_stock_photo_map_fallback(self):
        html = self.client.get(reverse("core:contact")).content.decode()
        for needle in ('class="contact-tiles"', "tel:+919360655255", "wa.me/919360655255", 'id="enquiry-form"', 'name="website"',
                       "images/demo/salon-interior.webp", "Demo interior · not our premises", "not the DQ Aesthetic premises", "Open in Google Maps",
                       "maps/search/?api=1&query=", "Opening hours", "Good to know.", "faq-section",
                       'class="faq-number"', 'class="faq-toggle"'):
            self.assertIn(needle, html, needle)
        self.assertIn("This stock interior photo is not our premises", html)
        self.assertNotIn("<iframe", html)

    def test_contact_hours_merge_consecutive_days_with_matching_hours(self):
        html = self.client.get(reverse("core:contact")).content.decode()
        self.assertIn("<span>Mon – Sat</span><span>10:00 AM – 7:30 PM</span>", html)
        self.assertIn("<span>Sun</span><span>Closed</span>", html)
        for day in ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"):
            self.assertNotIn(f"<span>{day}</span>", html)

    def test_real_embed_replaces_the_placeholder(self):
        SiteSettings.objects.filter(pk=1).update(map_embed_url="https://www.google.com/maps/embed?pb=EXAMPLE")
        html = self.client.get(reverse("core:contact")).content.decode()
        self.assertIn("<iframe", html)
        self.assertIn("pb=EXAMPLE", html)
        self.assertNotIn("map-placeholder", html)
        self.assertNotIn("Demo placeholder", html)

    def test_email_tile_only_when_configured(self):
        self.assertNotIn("mailto:", self.client.get(reverse("core:contact")).content.decode())
        SiteSettings.objects.filter(pk=1).update(email="hello@example.com")
        self.assertIn("mailto:hello@example.com", self.client.get(reverse("core:contact")).content.decode())

    def test_form_still_works(self):
        r = self.client.post(reverse("core:contact"), {"name": "Asha", "phone": "9876543210", "message": "Hi"}, headers={"x-requested-with": "fetch"})
        self.assertTrue(r.json()["ok"])
