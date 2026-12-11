"""
Load projects, skills, and experience from content/portfolio.yaml.

Run:  python manage.py seed_portfolio

Safe to run many times:
- Projects are matched by slug, skills by (name, category),
  experience by (kind, organization, role). Matches are updated, new ones created.
- Rows that are no longer in the file are deleted, so the file stays the
  single source of truth.
- Contact messages and user accounts are never touched.
"""

from pathlib import Path

import yaml
from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction

from portfolio.models import Experience, Project, Skill

CONTENT_FILE = Path(settings.BASE_DIR) / "content" / "portfolio.yaml"


class Command(BaseCommand):
    help = "Load portfolio content from content/portfolio.yaml (safe to re-run)."

    @transaction.atomic  # all-or-nothing: a bad file never leaves half-loaded data
    def handle(self, *args, **options):
        data = yaml.safe_load(CONTENT_FILE.read_text(encoding="utf-8"))

        # --- Projects ---
        project_slugs = []
        for item in data.get("projects", []):
            slug = item.pop("slug")
            for field in ("description", "image", "image_alt", "video_url", "github_url", "demo_url"):
                item.setdefault(field, "")
            item.setdefault("extra_sections", [])
            Project.objects.update_or_create(slug=slug, defaults=item)
            project_slugs.append(slug)
        Project.objects.exclude(slug__in=project_slugs).delete()

        # --- Skills ---
        skill_ids = []
        for order, item in enumerate(data.get("skills", []), start=1):
            item.setdefault("display_order", order)
            item.setdefault("note", "")
            skill, _ = Skill.objects.update_or_create(
                name=item.pop("name"), category=item.pop("category"), defaults=item
            )
            skill_ids.append(skill.id)
        Skill.objects.exclude(id__in=skill_ids).delete()

        # --- Experience ---
        exp_ids = []
        for item in data.get("experience", []):
            # A field left out of the file means "blank", not "keep the old value".
            for field in ("location", "dates", "bullets"):
                item.setdefault(field, "")
            exp, _ = Experience.objects.update_or_create(
                kind=item.pop("kind"),
                organization=item.pop("organization"),
                role=item.pop("role", ""),
                defaults=item,
            )
            exp_ids.append(exp.id)
        Experience.objects.exclude(id__in=exp_ids).delete()

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {len(project_slugs)} projects, {len(skill_ids)} skills, "
                f"{len(exp_ids)} experience entries."
            )
        )
