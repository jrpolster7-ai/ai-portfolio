from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.staticfiles import finders
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ContactForm
from .models import ContactMessage, Experience, Project, Skill

# Web copy of the resume, WITHOUT phone number or street address.
RESUME_PDF = "resume/Joe_Polster_Resume.pdf"


def home(request):
    """Landing page: intro, every project as a card, and a skills snapshot."""
    context = {
        "projects": Project.objects.all(),
        "skills": Skill.objects.filter(category__in=["ai", "dev", "data"]),
    }
    return render(request, "portfolio/home.html", context)


def about(request):
    context = {
        "education": Experience.objects.filter(kind="education"),
        # Only titles show here, so "Campus Organizations" would be too vague.
        # The Resume page still lists it with the specific clubs.
        "leadership": Experience.objects.filter(kind="leadership").exclude(
            organization="Campus Organizations"
        ),
    }
    return render(request, "portfolio/about.html", context)


def project_list(request):
    """All projects, optionally filtered by category: /projects/?category=automation"""
    projects = Project.objects.all()
    selected = request.GET.get("category", "")
    valid_categories = dict(Project.CATEGORY_CHOICES)
    if selected in valid_categories:
        projects = projects.filter(category=selected)
    else:
        selected = ""

    # Only offer filter buttons for categories that actually have projects.
    used = set(Project.objects.values_list("category", flat=True))
    categories = [(key, label) for key, label in Project.CATEGORY_CHOICES if key in used]

    context = {"projects": projects, "categories": categories, "selected": selected}
    return render(request, "portfolio/project_list.html", context)


def project_detail(request, slug):
    """One project, looked up by the slug in the URL (e.g. /projects/chatbot/)."""
    project = get_object_or_404(Project, slug=slug)

    # Previous / next links so a visitor can walk through every project in order.
    projects = list(Project.objects.all())
    index = projects.index(project)
    context = {
        "project": project,
        "previous_project": projects[index - 1] if index > 0 else None,
        "next_project": projects[index + 1] if index < len(projects) - 1 else None,
    }
    return render(request, "portfolio/project_detail.html", context)


def skills(request):
    # Sort categories in the order they're listed in Skill.CATEGORY_CHOICES (AI first),
    # keeping each category together so the template can group them with {% regroup %}.
    category_rank = {key: rank for rank, (key, _) in enumerate(Skill.CATEGORY_CHOICES)}
    skills = sorted(Skill.objects.all(), key=lambda s: (category_rank.get(s.category, 99), s.display_order))
    return render(request, "portfolio/skills.html", {"skills": skills})


def resume(request):
    context = {
        "education": Experience.objects.filter(kind="education"),
        "work": Experience.objects.filter(kind="work"),
        "leadership": Experience.objects.filter(kind="leadership"),
        "resume_pdf": RESUME_PDF if finders.find(RESUME_PDF) else None,
    }
    return render(request, "portfolio/resume.html", context)


def contact(request):
    """Show the contact form; on a valid POST, save the message and redirect."""
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            if not form.is_spam():
                form.save()
            # Same response for spam, so bots can't tell they were caught.
            messages.success(request, "Thanks for reaching out! I'll get back to you soon.")
            # Redirect after POST so refreshing the page doesn't send the message twice.
            return redirect("contact")
    else:
        form = ContactForm()
    return render(request, "portfolio/contact.html", {"form": form})


# ---------- Staff-only inbox (requires login) ----------

def staff_required(view):
    """Logged-in staff only. Visitors go to the login page; non-staff users get 403."""

    @login_required
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied
        return view(request, *args, **kwargs)

    return wrapper


@staff_required
def inbox(request):
    messages_qs = ContactMessage.objects.all()  # newest first (model ordering)
    context = {
        "contact_messages": messages_qs,
        "unread_count": messages_qs.filter(is_read=False).count(),
    }
    return render(request, "portfolio/inbox.html", context)


@staff_required
def message_detail(request, pk):
    message = get_object_or_404(ContactMessage, pk=pk)
    if not message.is_read:
        message.is_read = True
        message.save(update_fields=["is_read"])
    return render(request, "portfolio/message_detail.html", {"message": message})


@staff_required
@require_POST
def message_mark_unread(request, pk):
    message = get_object_or_404(ContactMessage, pk=pk)
    message.is_read = False
    message.save(update_fields=["is_read"])
    messages.info(request, f'Marked "{message.subject}" as unread.')
    return redirect("inbox")


@staff_required
@require_POST
def message_delete(request, pk):
    message = get_object_or_404(ContactMessage, pk=pk)
    message.delete()
    messages.info(request, f'Deleted "{message.subject}".')
    return redirect("inbox")
