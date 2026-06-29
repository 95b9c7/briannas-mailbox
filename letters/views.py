"""REST API views and page views for Brianna's Mailbox."""

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .models import DiscoveredLetter, LoveLetter
from .serializers import (
    DashboardSerializer,
    DiscoveredLetterSerializer,
    LoveLetterAdminSerializer,
    LoveLetterSerializer,
    MailboxStatusSerializer,
)
from .services import (
    get_dashboard_stats,
    get_mailbox_status,
    open_random_letter,
    toggle_favorite,
)


@ensure_csrf_cookie
def home(request):
    """Main mailbox experience for Brianna."""
    return render(request, "index.html")


@ensure_csrf_cookie
def admin_panel(request):
    """Secure admin UI for Aaric."""
    return render(request, "admin_panel.html")


@api_view(["GET"])
@permission_classes([AllowAny])
def mailbox_status(request):
    """Return flag state and unread count for the homepage."""
    data = get_mailbox_status()
    serializer = MailboxStatusSerializer(data)
    return Response(serializer.data)


@api_view(["POST"])
@permission_classes([AllowAny])
def open_mailbox(request):
    """
    Open the mailbox: pick a weighted random letter, mark as discovered,
    and lower the flag if unread mail was consumed.
    """
    letter = open_random_letter()
    if letter is None:
        return Response(
            {"detail": "No letters in the mailbox yet. Aaric will write soon!"},
            status=status.HTTP_404_NOT_FOUND,
        )
    serializer = LoveLetterSerializer(letter)
    return Response(serializer.data)


@api_view(["POST"])
@permission_classes([AllowAny])
def favorite_letter(request, letter_id):
    """Toggle favorite heart on a letter."""
    if not LoveLetter.objects.filter(pk=letter_id).exists():
        return Response({"detail": "Letter not found."}, status=status.HTTP_404_NOT_FOUND)
    is_favorite = toggle_favorite(letter_id)
    return Response({"is_favorite": is_favorite})


@api_view(["GET"])
@permission_classes([AllowAny])
def memory_book(request):
    """All letters Brianna has previously discovered."""
    discoveries = DiscoveredLetter.objects.select_related("letter").all()
    serializer = DiscoveredLetterSerializer(discoveries, many=True)
    return Response(serializer.data)


@api_view(["POST"])
@permission_classes([AllowAny])
def admin_login(request):
    """Authenticate Aaric and start a session."""
    username = request.data.get("username", "")
    password = request.data.get("password", "")
    user = authenticate(request, username=username, password=password)
    if user is None:
        return Response(
            {"detail": "Invalid username or password."},
            status=status.HTTP_401_UNAUTHORIZED,
        )
    login(request, user)
    return Response({"detail": "Welcome back, Aaric.", "username": user.username})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def admin_logout(request):
    """End admin session."""
    logout(request)
    return Response({"detail": "Logged out."})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def admin_me(request):
    """Check whether the current session is authenticated."""
    return Response({"authenticated": True, "username": request.user.username})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def admin_dashboard(request):
    """Dashboard stats for the admin panel."""
    data = get_dashboard_stats()
    serializer = DashboardSerializer(data)
    return Response(serializer.data)


class LoveLetterAdminViewSet(viewsets.ModelViewSet):
    """
    CRUD for love letters — restricted to authenticated admin (Aaric).
    Creating a letter automatically raises the mailbox flag via model save().
    """

    queryset = LoveLetter.objects.all()
    serializer_class = LoveLetterAdminSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=["get"], url_path="categories")
    def categories(self, request):
        """Return available letter categories for the admin form."""
        return Response(
            [{"value": c.value, "label": c.label} for c in LoveLetter.Category]
        )
