import re
from io import StringIO

from django.conf import settings
from django.contrib.auth.models import User
from django.contrib.staticfiles import finders
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import ContactMessage, Experience, Project, Skill

VALID_MESSAGE = {
    "name": "Ada Recruiter",
    "email": "ada@example.com",
    "subject": "Internship",
    "message": "Loved your LangChain project.",
}


class PublicPagesTests(TestCase):
    def setUp(self):
        Project.objects.create(
            title="Chatbot Project", slug="chatbot", summary="s", business_problem="b",
            category="conversational-ai", tools_used="Chatbase", key_features="f",
            my_role="r", challenges="c", lessons_learned="l",
        )

    def test_every_public_page_loads(self):
        for name in ["home", "about", "project_list", "skills", "resume", "contact", "login"]:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_project_detail_loads_and_unknown_slug_is_404(self):
        self.assertContains(self.client.get(reverse("project_detail", args=["chatbot"])), "Chatbot Project")
        self.assertEqual(self.client.get(reverse("project_detail", args=["nope"])).status_code, 404)


class ContactFormTests(TestCase):
    def test_valid_message_is_saved_and_redirects(self):
        response = self.client.post(reverse("contact"), VALID_MESSAGE, follow=True)
        self.assertRedirects(response, reverse("contact"))
        self.assertContains(response, "Thanks for reaching out")
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_invalid_message_shows_errors_and_saves_nothing(self):
        response = self.client.post(reverse("contact"), {**VALID_MESSAGE, "email": "not-an-email"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "is-invalid")
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_spam_trap_discards_message_silently(self):
        response = self.client.post(reverse("contact"), {**VALID_MESSAGE, "website": "spam.example"}, follow=True)
        self.assertContains(response, "Thanks for reaching out")
        self.assertEqual(ContactMessage.objects.count(), 0)


class InboxAccessTests(TestCase):
    def setUp(self):
        self.staff = User.objects.create_user("joe", password="test-pass-123", is_staff=True)
        self.visitor = User.objects.create_user("visitor", password="test-pass-123")
        self.msg = ContactMessage.objects.create(**VALID_MESSAGE)

    def test_anonymous_user_is_sent_to_login(self):
        response = self.client.get(reverse("inbox"))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('inbox')}")

    def test_non_staff_user_is_forbidden(self):
        self.client.login(username="visitor", password="test-pass-123")
        self.assertEqual(self.client.get(reverse("inbox")).status_code, 403)

    def test_staff_can_read_message_and_it_becomes_read(self):
        self.client.login(username="joe", password="test-pass-123")
        self.assertContains(self.client.get(reverse("inbox")), "Internship")
        self.assertContains(self.client.get(reverse("message_detail", args=[self.msg.pk])), "Loved your LangChain")
        self.msg.refresh_from_db()
        self.assertTrue(self.msg.is_read)

    def test_mark_unread_and_delete_require_post(self):
        self.client.login(username="joe", password="test-pass-123")
        self.assertEqual(self.client.get(reverse("message_delete", args=[self.msg.pk])).status_code, 405)
        self.client.post(reverse("message_mark_unread", args=[self.msg.pk]))
        self.msg.refresh_from_db()
        self.assertFalse(self.msg.is_read)
        self.client.post(reverse("message_delete", args=[self.msg.pk]))
        self.assertFalse(ContactMessage.objects.exists())

    def test_login_then_logout(self):
        response = self.client.post(reverse("login"), {"username": "joe", "password": "test-pass-123"})
        self.assertRedirects(response, reverse("inbox"))
        response = self.client.post(reverse("logout"))
        self.assertRedirects(response, reverse("home"))
        self.assertRedirects(self.client.get(reverse("inbox")), f"{reverse('login')}?next={reverse('inbox')}")


class ProjectModelTests(TestCase):
    def test_youtube_id_from_common_link_formats(self):
        for url in [
            "https://www.youtube.com/watch?v=qiNr-0UpFIA",
            "https://youtu.be/qiNr-0UpFIA",
            "https://www.youtube.com/shorts/qiNr-0UpFIA",
        ]:
            with self.subTest(url=url):
                self.assertEqual(Project(video_url=url).youtube_id, "qiNr-0UpFIA")
        self.assertEqual(Project(video_url="").youtube_id, "")


class SeededContentTests(TestCase):
    """Checks the real content in content/portfolio.yaml against the assignment requirements."""

    @classmethod
    def setUpTestData(cls):
        call_command("seed_portfolio", stdout=StringIO())

    def all_page_urls(self):
        urls = [reverse(n) for n in ["home", "about", "project_list", "skills", "resume", "contact"]]
        return urls + [p.get_absolute_url() for p in Project.objects.all()]

    def test_all_projects_are_loaded(self):
        self.assertEqual(
            set(Project.objects.values_list("slug", flat=True)),
            {"chatbot", "n8n-agent-workflow", "langchain-agent", "google-ai-studio-media", "machine-learning",
             "pickleball"},
        )

    def test_every_project_page_has_all_required_sections(self):
        required_fields = ["title", "summary", "business_problem", "tools_used", "key_features",
                           "my_role", "challenges", "lessons_learned"]
        headings = ["Business problem", "Tools used", "Key features", "My role",
                    "Biggest challenge", "What I learned", "Links"]
        for project in Project.objects.all():
            with self.subTest(project=project.slug):
                for field in required_fields:
                    value = getattr(project, field)
                    self.assertTrue(value.strip(), f"{field} is empty")
                    self.assertNotIn("TODO:", value, f"{field} still has a TODO")
                self.assertTrue(project.has_image or project.youtube_id, "no screenshot or video")
                response = self.client.get(project.get_absolute_url())
                for heading in headings:
                    self.assertContains(response, heading)

    def test_no_placeholders_left_on_any_page(self):
        for url in self.all_page_urls():
            with self.subTest(url=url):
                self.assertNotContains(self.client.get(url), "todo-placeholder")

    def test_no_phone_numbers_on_any_page(self):
        phone = re.compile(r"\(?\b\d{3}\)?[\s.-]\d{3}-\d{4}\b")
        for url in self.all_page_urls():
            with self.subTest(url=url):
                self.assertIsNone(phone.search(self.client.get(url).content.decode()))

    def test_contact_page_shows_email_and_linkedin(self):
        response = self.client.get(reverse("contact"))
        self.assertContains(response, settings.SITE_CONTACT["email"])
        self.assertContains(response, settings.SITE_CONTACT["linkedin"])

    def test_extra_sections_show_with_working_images(self):
        project = Project.objects.get(slug="google-ai-studio-media")
        response = self.client.get(project.get_absolute_url())
        self.assertEqual(len(project.extra_sections), 3)
        for section in project.extra_sections:
            self.assertContains(response, section["heading"])
            for image in section.get("images", []):
                self.assertIsNotNone(finders.find(image["file"]), image["file"])
                self.assertTrue(image["alt"])
                self.assertContains(response, image["file"])

    def test_trailer_and_chatbot_pages_point_to_their_demos(self):
        trailer = Project.objects.get(slug="google-ai-studio-media")
        response = self.client.get(trailer.get_absolute_url())
        self.assertContains(response, f'href="{trailer.video_url}"')
        self.assertNotContains(response, "No public link")
        response = self.client.get(reverse("project_detail", args=["chatbot"]))
        self.assertContains(response, "The live demo is the chat bubble")
        self.assertNotContains(response, "No public link")

    def test_campus_organizations_only_on_resume(self):
        self.assertNotContains(self.client.get(reverse("about")), "Campus Organizations")
        self.assertContains(self.client.get(reverse("resume")), "Club Tennis")

    def test_chatbot_widget_once_on_every_page(self):
        widget = "www.chatbase.co/embed.min.js"
        for url in self.all_page_urls() + [reverse("login")]:
            with self.subTest(url=url):
                self.assertContains(self.client.get(url), widget, count=1)

    def test_resume_page_links_to_pdf(self):
        self.assertContains(self.client.get(reverse("resume")), "Joe_Polster_Resume.pdf")

    def test_skills_grouped_with_ai_first(self):
        html = self.client.get(reverse("skills")).content.decode()
        self.assertLess(html.index("AI &amp; Automation"), html.index("Business Tools"))

    def test_seeding_twice_does_not_duplicate(self):
        counts = (Project.objects.count(), Skill.objects.count(), Experience.objects.count())
        call_command("seed_portfolio", stdout=StringIO())
        self.assertEqual(counts, (Project.objects.count(), Skill.objects.count(), Experience.objects.count()))

    def test_custom_404_page(self):
        response = self.client.get("/this-page-does-not-exist/")
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, "Page not found", status_code=404)
