from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    # Public pages
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("projects/", views.project_list, name="project_list"),
    path("projects/<slug:slug>/", views.project_detail, name="project_detail"),
    path("skills/", views.skills, name="skills"),
    path("resume/", views.resume, name="resume"),
    path("contact/", views.contact, name="contact"),

    # Authentication (Django's built-in login/logout views)
    path(
        "login/",
        auth_views.LoginView.as_view(redirect_authenticated_user=True),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),  # POST only

    # Staff-only inbox for contact form messages
    path("inbox/", views.inbox, name="inbox"),
    path("inbox/<int:pk>/", views.message_detail, name="message_detail"),
    path("inbox/<int:pk>/unread/", views.message_mark_unread, name="message_mark_unread"),
    path("inbox/<int:pk>/delete/", views.message_delete, name="message_delete"),
]
