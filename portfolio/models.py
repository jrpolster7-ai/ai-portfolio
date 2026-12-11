import re

from django.contrib.staticfiles import finders
from django.db import models
from django.urls import reverse


def split_lines(text):
    """Turn a block of text (one item per line) into a clean list."""
    return [line.strip(" -•\t") for line in text.splitlines() if line.strip(" -•\t")]


class Project(models.Model):
    """One portfolio project. Content is loaded from content/portfolio.yaml."""

    CATEGORY_CHOICES = [
        ("conversational-ai", "Conversational AI"),
        ("automation", "Automation & Agents"),
        ("generative-media", "Generative Media"),
        ("machine-learning", "Machine Learning"),
        ("web-development", "Web Development"),
    ]

    title = models.CharField(max_length=120)
    slug = models.SlugField(unique=True, help_text="Used in the URL, e.g. /projects/chatbot/")
    summary = models.CharField(max_length=300, help_text="One sentence.")
    description = models.TextField(blank=True)
    business_problem = models.TextField()
    category = models.CharField(max_length=40, choices=CATEGORY_CHOICES)
    tools_used = models.TextField(help_text="One tool per line.")
    key_features = models.TextField(help_text="One feature per line.")
    my_role = models.TextField()
    challenges = models.TextField()
    lessons_learned = models.TextField()
    image = models.CharField(
        max_length=200,
        blank=True,
        help_text="Path inside static/, e.g. img/projects/chatbot.png",
    )
    image_alt = models.CharField(max_length=200, blank=True)
    video_url = models.URLField(
        blank=True,
        help_text="YouTube link, e.g. https://www.youtube.com/watch?v=VIDEO_ID. Shown in place of the screenshot.",
    )
    extra_sections = models.JSONField(
        default=list,
        blank=True,
        help_text="Optional extra page sections: a list of {heading, icon, text, facts, images}.",
    )
    github_url = models.URLField(blank=True)
    demo_url = models.URLField(blank=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "title"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("project_detail", args=[self.slug])

    @property
    def tools_list(self):
        return split_lines(self.tools_used)

    @property
    def features_list(self):
        return split_lines(self.key_features)

    @property
    def youtube_id(self):
        """The video ID from a YouTube link (watch?v=, youtu.be/, or /shorts/), or ''."""
        match = re.search(r"(?:v=|youtu\.be/|/shorts/|/embed/)([\w-]{11})", self.video_url or "")
        return match.group(1) if match else ""

    @property
    def has_image(self):
        """True only if the screenshot file actually exists in static/."""
        return bool(self.image) and finders.find(self.image) is not None


class Skill(models.Model):
    CATEGORY_CHOICES = [
        ("ai", "AI & Automation"),
        ("dev", "Programming & Web"),
        ("data", "Data & Analytics"),
        ("business", "Finance & Business"),
        ("professional", "Professional Skills"),
        ("tools", "Business Tools"),
    ]

    name = models.CharField(max_length=80)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    note = models.CharField(max_length=200, blank=True, help_text="Where I used it (optional).")
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["category", "display_order", "name"]
        constraints = [
            models.UniqueConstraint(fields=["name", "category"], name="unique_skill_per_category")
        ]

    def __str__(self):
        return f"{self.name} ({self.get_category_display()})"


class Experience(models.Model):
    KIND_CHOICES = [
        ("education", "Education"),
        ("work", "Work Experience"),
        ("leadership", "Honors & Leadership"),
    ]

    kind = models.CharField(max_length=20, choices=KIND_CHOICES, default="work")
    organization = models.CharField(max_length=120)
    role = models.CharField(max_length=120, blank=True)
    location = models.CharField(max_length=120, blank=True)
    dates = models.CharField(max_length=60, blank=True, help_text='Free text, e.g. "Summer 2026"')
    bullets = models.TextField(blank=True, help_text="One bullet per line.")
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["kind", "display_order"]
        verbose_name_plural = "experience"

    def __str__(self):
        return f"{self.role} at {self.organization}" if self.role else self.organization

    @property
    def bullet_list(self):
        return split_lines(self.bullets)


class ContactMessage(models.Model):
    """A message sent through the public contact form. Read it in the staff inbox."""

    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=150)
    message = models.TextField(max_length=3000)
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.subject} from {self.name}"
