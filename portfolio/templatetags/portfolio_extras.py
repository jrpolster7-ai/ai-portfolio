"""Template helpers. Load in a template with {% load portfolio_extras %}."""

from django import template
from django.utils.html import format_html, linebreaks
from django.utils.safestring import mark_safe

register = template.Library()


def _todo_badge(text):
    return format_html('<span class="todo-placeholder" title="Content still needed">{}</span>', text)


@register.filter
def todo(value):
    """Short text: show 'TODO: ...' content as a yellow placeholder, otherwise as-is."""
    text = str(value or "")
    return _todo_badge(text) if text.startswith("TODO:") else text


@register.filter
def prose(value):
    """Longer text: same TODO handling, otherwise split into <p> paragraphs (HTML-escaped)."""
    text = str(value or "")
    if text.startswith("TODO:"):
        return format_html("<p>{}</p>", _todo_badge(text))
    return mark_safe(linebreaks(text, autoescape=True))


CATEGORY_ICONS = {
    "conversational-ai": "bi-chat-dots",
    "automation": "bi-diagram-3",
    "generative-media": "bi-camera-reels",
    "machine-learning": "bi-graph-up",
    "web-development": "bi-code-slash",
}


@register.filter
def category_icon(category):
    """Bootstrap Icons class for a project category."""
    return CATEGORY_ICONS.get(category, "bi-lightbulb")
