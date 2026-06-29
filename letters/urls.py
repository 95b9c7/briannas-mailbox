"""URL routes for the letters app."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r"admin/letters", views.LoveLetterAdminViewSet, basename="admin-letters")

urlpatterns = [
    path("", views.home, name="home"),
    path("admin-panel/", views.admin_panel, name="admin-panel"),
    path("api/mailbox/status/", views.mailbox_status, name="mailbox-status"),
    path("api/mailbox/open/", views.open_mailbox, name="open-mailbox"),
    path(
        "api/letters/<int:letter_id>/favorite/",
        views.favorite_letter,
        name="favorite-letter",
    ),
    path("api/memory-book/", views.memory_book, name="memory-book"),
    path("api/admin/login/", views.admin_login, name="admin-login"),
    path("api/admin/logout/", views.admin_logout, name="admin-logout"),
    path("api/admin/me/", views.admin_me, name="admin-me"),
    path("api/admin/dashboard/", views.admin_dashboard, name="admin-dashboard"),
    path("api/", include(router.urls)),
]
