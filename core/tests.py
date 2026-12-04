from datetime import timedelta

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from enquiries.models import Enquiry
from offers.models import Offer
from services.models import Service


class PublicSiteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", verbosity=0)

    def test_all_public_pages_render(self):
        for name in ["core:home", "core:about", "core:contact", "services:list", "gallery:list", "offers:list"]:
            r = self.client.get(reverse(name))
            self.assertEqual(r.status_code, 200, name)

    def test_home_and_about_use_their_demo_photo_compositions(self):
        home = self.client.get(reverse("core:home"))
        self.assertContains(home, "images/demo/skin-glow.webp")
        self.assertContains(home, 'data-hero-src="/static/images/public/bridal-beauty.webp"')
        self.assertContains(home, "images/public/skin-treatment.webp")
        self.assertContains(home, "images/public/hair-service.webp")
        self.assertContains(home, "images/public/bridal-beauty.webp")
        self.assertContains(home, "Demo stock inspiration")
        self.assertContains(home, "hero-editorial")
        about = self.client.get(reverse("core:about"))
        self.assertContains(about, "intro-art-editorial")
        self.assertContains(about, "images/demo/skin-glow.webp")
        self.assertContains(about, "Demo stock inspiration")

    def test_home_booking_actions_follow_customer_permissions(self):
        service = Service.objects.get(name="Signature Hydra Facial")
        response = self.client.get(reverse("core:home"))
        login_next = f"{reverse('accounts:login')}?next=/client/book/%3Fservice%3D{service.pk}"
        self.assertContains(response, "Sign in to book</a>")
        self.assertContains(response, f'href="{login_next}">Sign in to book</a>')
        self.assertContains(response, 'href="/accounts/login/?next=/client/book/">Sign in to book</a>')

        self.client.force_login(User.objects.get(username="demo_customer"))
        response = self.client.get(reverse("core:home"))
        self.assertContains(response, f'href="/client/book/?service={service.pk}">Book now</a>')
        self.assertContains(response, 'href="/client/book/">Book an appointment</a>')

        self.client.force_login(User.objects.get(username="admin_demo"))
        response = self.client.get(reverse("core:home"))
        self.assertContains(response, 'href="/contact/">Contact us to book</a>')
        self.assertContains(response, 'href="/contact/?interest=Signature%20Hydra%20Facial">Ask about this service</a>')

    def test_customer_navbar_has_no_duplicate_booking_button(self):
        self.client.force_login(User.objects.get(username="demo_customer"))
        response = self.client.get(reverse("core:home"))
        navbar = response.content.decode().split('<nav class="nav"', 1)[1].split("</nav>", 1)[0]
        self.assertNotIn("Book an appointment", navbar)
        self.assertIn("My account", navbar)

    def test_sign_in_is_a_prominent_header_action_for_visitors(self):
        response = self.client.get(reverse("core:home"))
        self.assertContains(
            response,
            'class="btn btn-primary btn-small nav-signin"',
        )

    def test_offer_terms_show_latest_saved_text_and_line_breaks(self):
        offer = Offer.objects.get(title="Grand Opening: 15% off")
        offer.terms = "Updated first condition.\nUpdated second condition."
        offer.save()
        second_offer = Offer.objects.get(title="Bridal Trial Special")
        second_offer.terms = "Updated bridal offer condition."
        second_offer.save()
        response = self.client.get(reverse("offers:list"))
        self.assertContains(response, "Updated first condition.")
        self.assertContains(response, "Updated second condition.")
        self.assertContains(response, "Updated bridal offer condition.")
        self.assertContains(response, "<br>")
        self.assertEqual(response.content.decode().count('class="terms"'), 2)
        self.assertContains(response, "<span>02</span> Terms for")
        self.assertNotContains(response, "Before you book.")

    def test_services_come_from_database(self):
        r = self.client.get(reverse("services:list"))
        for s in Service.objects.active():
            self.assertContains(r, s.name)

    def test_book_service_action_avoids_forbidden_portal_redirects(self):
        service = Service.objects.get(name="Signature Hydra Facial")
        response = self.client.get(reverse("services:list"))
        login_next = f"{reverse('accounts:login')}?next=/client/book/%3Fservice%3D{service.pk}"
        self.assertContains(response, f'href="{login_next}">Sign in to book</a>')

        response = self.client.post(login_next, {"username": "demo_customer", "password": "DQCustomer#2026"})
        self.assertRedirects(response, f"{reverse('client:book')}?service={service.pk}", fetch_redirect_response=False)
        response = self.client.get(reverse("services:list"))
        self.assertContains(response, f'href="/client/book/?service={service.pk}">Book this service</a>')

        self.client.force_login(User.objects.get(username="admin_demo"))
        response = self.client.get(reverse("services:list"))
        self.assertContains(response, f'href="/contact/?interest=Signature%20Hydra%20Facial">Ask about this service</a>')
        self.assertNotContains(response, f'href="/client/book/?service={service.pk}">Book this service</a>')

    def test_inactive_service_hidden(self):
        s = Service.objects.first(); s.is_active = False; s.save()
        self.assertNotContains(self.client.get(reverse("services:list")), s.name)

    def test_expired_offers_not_shown(self):
        r = self.client.get(reverse("offers:list"))
        self.assertContains(r, "Grand Opening")
        self.assertEqual(r.content.decode().count('class="offer-deal"'), Offer.objects.current().count())
        self.assertNotContains(r, "Glow Facial Week")
        o = Offer.objects.get(title="Grand Opening: 15% off")
        o.valid_to = timezone.localdate() - timedelta(days=1); o.save()
        self.assertNotContains(self.client.get(reverse("offers:list")), "Grand Opening")

    def test_enquiry_saved_and_honeypot_blocks_bots(self):
        data = {"name": "Lakshmi", "phone": "9876543210", "message": "Bridal trial dates?"}
        r = self.client.post(reverse("core:contact"), data, headers={"x-requested-with": "fetch"})
        self.assertJSONEqual(r.content, {"ok": True, "message": "Thanks, we have your message and will call you soon."})
        self.assertTrue(Enquiry.objects.filter(name="Lakshmi", status="new").exists())
        n = Enquiry.objects.count()
        r = self.client.post(reverse("core:contact"), {**data, "website": "spam"}, headers={"x-requested-with": "fetch"})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(Enquiry.objects.count(), n)

    def test_enquiry_validation_errors(self):
        r = self.client.post(reverse("core:contact"), {"name": "", "phone": "x", "message": ""}, headers={"x-requested-with": "fetch"})
        self.assertEqual(r.status_code, 400)
        self.assertIn("phone", r.json()["errors"])
