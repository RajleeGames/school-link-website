from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import BlogPost, DemoEnquiry, FAQ, Feature, PricingPlan, SiteSettings


class PublicWebsiteTests(TestCase):
    def test_public_pages_render(self):
        for name in ["home", "features", "parent_communication", "solutions", "how_it_works", "pricing", "about", "contact", "blog", "privacy", "terms", "security"]:
            with self.subTest(page=name):
                response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, "School Link Academy")

    def test_sitemap_and_robots(self):
        self.assertEqual(self.client.get("/robots.txt").status_code, 200)
        self.assertEqual(self.client.get("/sitemap.xml").status_code, 200)
        self.assertRedirects(self.client.get("/favicon.ico"), "/static/assets/favicon.svg", status_code=301, fetch_redirect_response=False)
        sitemap = self.client.get("/sitemap.xml")
        self.assertContains(sitemap, "/privacy/")
        self.assertContains(sitemap, "/terms/")
        self.assertContains(sitemap, "/security/")

    def test_policy_terms_and_responsible_product_preview(self):
        privacy = self.client.get(reverse("privacy"))
        terms = self.client.get(reverse("terms"))
        self.assertContains(privacy, "Tanzania Personal Data Protection Act")
        self.assertContains(privacy, "does not hold pupils")
        self.assertContains(terms, "Submitting an enquiry")
        self.assertContains(terms, "separate written agreement")
        home = self.client.get(reverse("home"))
        self.assertContains(home, 'class="product-window"')
        self.assertContains(home, 'data-role="teachers"')
        self.assertContains(home, "Real application screenshot · Illustrated parent and report views")
        self.assertContains(home, 'school-link-live-dashboard.png')
        self.assertContains(home, 'class="report school-report-preview"')
        self.assertContains(home, 'phone-inner phone-parent-preview')
        self.assertNotContains(home, "Demo information for illustration only")
        self.assertContains(home, 'href="/privacy/"')
        self.assertContains(home, 'href="/terms/"')

    def test_new_public_content_sections(self):
        self.assertContains(self.client.get(reverse("home")), "One student journey.")
        features = self.client.get(reverse("features"))
        self.assertContains(features, 'data-feature-filters')
        self.assertContains(features, "RESPONSIBLE SETUP")
        self.assertContains(self.client.get(reverse("solutions")), "What we discuss")
        self.assertContains(self.client.get(reverse("how_it_works")), "A THOUGHTFUL ROLLOUT")
        self.assertContains(self.client.get(reverse("pricing")), "WHAT HAPPENS NEXT")
        self.assertContains(self.client.get(reverse("about")), "WHY SCHOOL LINK EXISTS")
        self.assertContains(self.client.get(reverse("home")), "Exam results delivered to parents.")
        self.assertContains(self.client.get(reverse("features")), "Bulk SMS for parents")
        self.assertContains(self.client.get(reverse("contact")), "Developed by WorldLink Security Systems")

    def test_interactive_parent_messaging_preview_and_photos(self):
        from pathlib import Path
        from django.conf import settings

        for page in ["home", "parent_communication"]:
            with self.subTest(page=page):
                response = self.client.get(reverse(page))
                self.assertContains(response, 'data-chat-demo')
                self.assertContains(response, 'data-chat-search')
                self.assertContains(response, 'data-chat-filter="notices"')
                self.assertContains(response, 'data-chat-compose')
                self.assertContains(response, "Preview only.")
                self.assertContains(response, "flag-tanzania.svg")
        self.assertNotContains(self.client.get(reverse("about")), "photos/about-team.jpg")
        self.assertNotContains(self.client.get(reverse("solutions")), "photos/solutions-family.jpg")
        self.assertContains(self.client.get("/sitemap.xml"), "/parent-communication/")

    def test_brand_and_language_switcher_across_pages(self):
        for name in ["home", "features", "contact", "site_search"]:
            with self.subTest(name=name):
                response = self.client.get(reverse(name))
                self.assertContains(response, "School Link Academy")
                self.assertContains(response, "school-link-academy.png")
                self.assertContains(response, 'data-language="sw"')
                self.assertContains(response, "assets/flag-uk.svg")
                self.assertContains(response, "assets/flag-tanzania.svg")
                self.assertContains(response, 'data-back-to-top')
                self.assertContains(response, 'name="q"')

    def test_photographic_cta_and_flag_assets_exist(self):
        from pathlib import Path
        from django.conf import settings

        assets = Path(settings.BASE_DIR) / "static" / "assets"
        for filename in ["flag-uk.svg", "flag-tanzania.svg"]:
            with self.subTest(asset=filename):
                self.assertTrue((assets / filename).is_file())
        stylesheet = (Path(settings.BASE_DIR) / "static" / "css" / "app.css").read_text(encoding="utf-8")
        script = (Path(settings.BASE_DIR) / "static" / "js" / "app.js").read_text(encoding="utf-8")
        self.assertNotIn("photos/home-classroom.jpg", stylesheet)
        self.assertIn(".cta-has-photo", stylesheet)
        self.assertIn("prefers-reduced-motion:reduce", stylesheet)
        self.assertNotIn("requestAnimationFrame(updatePhotoPositions)", script)

    def test_working_search_respects_visibility(self):
        Feature.objects.create(title="Bulk SMS Notices", slug="bulk-sms-notices", description="Parent messages", is_active=True)
        Feature.objects.create(title="Private SMS Notes", slug="private-sms-notes", description="Private", is_active=False)
        BlogPost.objects.create(title="SMS Tips", slug="sms-tips", excerpt="Parent SMS updates", body="Bulk SMS", published=True)
        BlogPost.objects.create(title="SMS Draft", slug="sms-draft", excerpt="Draft about SMS", body="Hidden", published=False)
        FAQ.objects.create(question="Do you send SMS?", answer="With an approved provider.", is_active=True)
        result = self.client.get(reverse("site_search"), {"q": "SMS"})
        self.assertEqual(result.status_code, 200)
        self.assertContains(result, "Bulk SMS Notices")
        self.assertContains(result, "SMS Tips")
        self.assertContains(result, "Do you send SMS?")
        self.assertNotContains(result, "Private SMS Notes")
        self.assertNotContains(result, "SMS Draft")
        self.assertContains(self.client.get(reverse("site_search"), {"q": "unusualsearch123"}), "No matching results yet")
        self.assertContains(self.client.get(reverse("site_search"), {"q": "privacy"}), "/privacy/")
        self.assertContains(self.client.get(reverse("site_search"), {"q": "contract"}), "/terms/")

    def test_social_links_are_opt_in(self):
        page = self.client.get("/")
        self.assertContains(page, 'aria-label="Find WorldLink on Facebook"')
        self.assertContains(page, 'aria-label="Find WorldLink on YouTube"')
        self.assertContains(page, 'aria-label="Find WorldLink on TikTok"')
        for name in ('social-web', 'social-twitter', 'social-linkedin'):
            self.assertNotContains(page, f'class="{name}"')
        self.assertContains(page, 'data-cookie-panel')
        self.assertContains(page, 'data-cookie-choice="necessary"')
        self.assertContains(page, 'data-cookie-choice="all"')
        self.assertContains(page, 'data-cookie-choice="custom"')
        self.assertContains(page, 'data-cookie-settings')
        self.assertContains(page, 'href="tel:+255780850748"')
        self.assertContains(page, 'href="tel:+255761989473"')
        SiteSettings.objects.create(instagram_url="https://www.instagram.com/example/", youtube_url="https://www.youtube.com/@example")
        configured = self.client.get("/")
        self.assertContains(configured, 'aria-label="WorldLink on Instagram"')
        self.assertContains(configured, 'aria-label="WorldLink on YouTube"')
        self.assertContains(configured, 'href="https://www.youtube.com/@example"')

    def test_security_and_logo_icons(self):
        from pathlib import Path
        from django.conf import settings

        security = self.client.get(reverse("security"))
        self.assertContains(security, "Backups &amp; recovery")
        self.assertContains(security, "No service can guarantee zero risk")
        home = self.client.get(reverse("home"))
        self.assertContains(home, "Built around trust")
        self.assertContains(home, "chat-photo-neema")
        self.assertContains(home, "report-logo")
        feature = Feature.objects.create(title="Students & admissions", slug="students-admissions", description="Admissions", is_active=True)
        self.assertContains(self.client.get(reverse("features")), '<span class="iconbox"><svg')
        self.assertIn(feature.pk, Feature.objects.values_list("pk", flat=True))
        script = (Path(settings.BASE_DIR) / "static" / "js" / "app.js").read_text(encoding="utf-8")
        self.assertIn('chat-photo-neema', script)
        self.assertNotIn('badge.textContent = chat.initials', script)

    def test_cms_features_and_plans(self):
        Feature.objects.create(title="School Fees", slug="school-fees", description="School finance details", is_active=True, highlights="Invoices\nReceipts")
        PricingPlan.objects.create(name="School Plan", slug="school-plan", tagline="For growing schools", benefits="Academics\nFinance")
        FAQ.objects.create(question="Is this for schools?", answer="Yes.")
        self.assertContains(self.client.get("/features/"), "School Fees")
        self.assertContains(self.client.get("/pricing/"), "School Plan")
        self.assertContains(self.client.get("/pricing/"), "Is this for schools?")
        response = self.client.get("/contact/?plan=school-plan")
        self.assertContains(response, "quotation for the School Plan plan")

    def test_public_packages_are_read_only_and_have_billing_switch(self):
        homepage = self.client.get(reverse("home"))
        pricing = self.client.get(reverse("pricing"))
        for response in (homepage, pricing):
            self.assertContains(response, 'data-plan-pricing')
            self.assertContains(response, 'data-plan-cycle="monthly"')
            self.assertContains(response, 'data-plan-cycle="annual"')
            self.assertContains(response, "49,000")
            self.assertContains(response, "490,000")
            self.assertContains(response, "119,000")
            self.assertContains(response, "1,190,000")
            self.assertContains(response, "Custom quote")
            self.assertContains(response, "Parent SMS module (credits separate)")
        self.assertEqual(PricingPlan.objects.count(), 0)
        self.assertContains(self.client.get("/contact/?plan=professional"), "quotation for the Professional plan")

    def test_existing_cms_package_edits_override_display_without_reseeding(self):
        PricingPlan.objects.create(
            name="Starter", slug="starter", tagline="A custom starter package",
            monthly_price=25000, annual_price=250000,
            benefits="Custom starter benefit", is_active=True,
        )
        PricingPlan.objects.create(name="Enterprise", slug="enterprise", tagline="Hidden", is_active=False)
        homepage = self.client.get(reverse("home"))
        self.assertContains(homepage, "25,000")
        self.assertContains(homepage, "Custom starter benefit")
        self.assertNotContains(homepage, "49,000")
        self.assertNotContains(homepage, 'href="/contact/?plan=enterprise"')
        self.assertEqual(PricingPlan.objects.count(), 2)

    def test_single_powered_by_worldlink_footer_attribution(self):
        response = self.client.get(reverse("pricing"))
        self.assertContains(response, 'class="footer-developer"', count=1)
        self.assertContains(response, "Powered by", count=1)
        self.assertNotContains(response, "Designed for Tanzanian schools · Developed by WorldLink Security Systems")

    def test_solution_anchors_exist(self):
        response = self.client.get("/solutions/")
        for anchor in ["primary", "secondary", "campuses"]:
            self.assertContains(response, f'id="{anchor}"', count=1)

    def test_portal_link_requires_configuration(self):
        response = self.client.get("/")
        self.assertContains(response, 'data-portal-link')
        SiteSettings.objects.create(portal_url="https://example.org/school-login/")
        response = self.client.get("/")
        self.assertContains(response, "https://example.org/school-login/")

    def test_public_navigation_keeps_school_registration_last_in_portal_menu(self):
        response = self.client.get("/")
        markup = response.content.decode("utf-8")
        primary = markup.split('<nav class="site-nav"', 1)[1].split("</nav>", 1)[0]
        self.assertNotIn("WorldLink Security ↗", primary)
        self.assertNotIn("Privacy Policy", primary)
        self.assertNotIn("Terms &amp; Conditions", primary)
        self.assertIn('class="mobile-portal-links"', primary)
        self.assertIn('data-school-portal-menu', markup)
        portal = markup.split('class="school-portal-options"', 1)[1].split("</div>", 1)[0]
        self.assertLess(portal.index("School login"), portal.index("Register school"))


class EnquiryTests(TestCase):
    def make_payload(self):
        return {
            "full_name": "Miraji Ally", "school_name": "Moshi School",
            "email": "example@example.org", "phone": "+255712345678",
            "inquiry_type": "demo", "message": "We would like a walkthrough.",
            "website": "",
        }

    def test_contact_enquiry_is_saved_and_redirects(self):
        response = self.client.post("/contact/", data=self.make_payload())
        self.assertRedirects(response, "/contact/")
        self.assertEqual(DemoEnquiry.objects.count(), 1)

    def test_honeypot_blocks_submission(self):
        payload = self.make_payload()
        payload["website"] = "spam-website.example"
        response = self.client.post("/contact/", data=payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(DemoEnquiry.objects.count(), 0)

    def test_repeated_requests_limited(self):
        for _ in range(3):
            self.client.post("/contact/", data=self.make_payload())
        response = self.client.post("/contact/", data=self.make_payload())
        self.assertContains(response, "Please wait a few minutes")
        self.assertEqual(DemoEnquiry.objects.count(), 3)


class BlogTests(TestCase):
    ARTICLE_SLUG = "schoolink-academy-tanzania-schools"

    def test_seed_creates_public_article_and_is_idempotent(self):
        call_command("seed_website", verbosity=0)
        post = BlogPost.objects.get(slug=self.ARTICLE_SLUG)
        self.assertTrue(post.published)
        self.assertLessEqual(post.published_at, timezone.now())

        detail = self.client.get(post.get_absolute_url() + "?utm_source=chatgpt.com")
        self.assertEqual(detail.status_code, 200)
        self.assertContains(detail, post.title)
        self.assertContains(detail, '<meta property="og:type" content="article">')
        self.assertContains(detail, '"@type": "BlogPosting"')
        self.assertContains(self.client.get(reverse("blog")), post.get_absolute_url())
        self.assertContains(self.client.get("/sitemap.xml"), post.get_absolute_url())

        post.title = "Edited article title"
        post.save()
        call_command("seed_website", verbosity=0)
        self.assertEqual(BlogPost.objects.filter(slug=self.ARTICLE_SLUG).count(), 1)
        post.refresh_from_db()
        self.assertEqual(post.title, "Edited article title")

    def test_unpublished_and_missing_articles_remain_private(self):
        draft = BlogPost.objects.create(
            title="Private draft", slug="private-draft", excerpt="Not public",
            body="Draft text", published=False,
        )
        self.assertEqual(self.client.get(draft.get_absolute_url()).status_code, 404)
        self.assertEqual(self.client.get("/blog/does-not-exist/").status_code, 404)


class WebsitePhotoTests(TestCase):
    def test_seeded_slots_and_light_only_header(self):
        from .models import WebsitePhoto
        self.assertEqual(WebsitePhoto.objects.count(), 18)
        for name in ('home', 'about', 'contact', 'pricing'):
            response = self.client.get(reverse(name))
            self.assertNotContains(response, 'data-theme-toggle')
            self.assertNotContains(response, 'assets/photos/')
        self.assertContains(self.client.get(reverse('home')), 'school-link-live-dashboard.png')

    def test_admin_upload_replaces_only_its_section(self):
        import io
        import tempfile
        from PIL import Image
        from django.contrib.auth import get_user_model
        from django.core.files.uploadedfile import SimpleUploadedFile
        from django.test import override_settings
        from .models import WebsitePhoto
        user = get_user_model().objects.create_superuser('photo-admin', 'admin@example.test', 'test-secret')
        self.client.force_login(user)
        with tempfile.TemporaryDirectory() as directory, override_settings(MEDIA_ROOT=directory):
            photo = WebsitePhoto.objects.get(slot='about_team')
            url = reverse('admin:website_websitephoto_change', args=[photo.pk])
            self.assertContains(self.client.get(url), 'Current image')
            buf = io.BytesIO()
            Image.new('RGB', (300, 200), 'white').save(buf, 'PNG')
            response = self.client.post(url, {'image': SimpleUploadedFile('team.png', buf.getvalue(), content_type='image/png'), 'alt_text': 'School staff at work', 'fit': 'contain', 'position': 'top', '_save': 'Save'})
            self.assertEqual(response.status_code, 302)
            photo.refresh_from_db()
            self.assertTrue(photo.image.storage.exists(photo.image.name))
            self.assertContains(self.client.get(reverse('about')), photo.image.url)
            self.assertContains(self.client.get(reverse('about')), 'fit-contain position-top')
            self.assertNotContains(self.client.get(reverse('home')), photo.image.url)
            response = self.client.post(url, {'image-clear': 'on', 'alt_text': '', 'fit': 'contain', 'position': 'center', '_save': 'Save'})
            self.assertEqual(response.status_code, 302)
            photo.refresh_from_db()
            self.assertFalse(photo.image)
            self.assertNotContains(self.client.get(reverse('about')), 'School staff at work')

    def test_admin_rejects_fake_image(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        from .admin import WebsitePhotoForm
        from .models import WebsitePhoto
        form = WebsitePhotoForm(data={'alt_text': 'Fake', 'fit': 'contain', 'position': 'center'}, files={'image': SimpleUploadedFile('fake.jpg', b'not a photo')}, instance=WebsitePhoto.objects.get(slot='home_security'))
        self.assertFalse(form.is_valid())
        self.assertIn('image', form.errors)
