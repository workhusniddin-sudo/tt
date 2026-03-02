import json
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib.auth.models import Group
from django.http import JsonResponse
from django.views.decorators.http import require_POST, require_GET
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from django.middleware.csrf import get_token

User = get_user_model()

READERS_GROUP = "Readers"
EDITORS_GROUP = "Editors"

def _get_data(request):
    if request.content_type and "application/json" in request.content_type:
        try:
            return json.loads(request.body.decode("utf-8") or "{}")
        except Exception:
            return {}
    return request.POST


def _ensure_groups():
    Group.objects.get_or_create(name=READERS_GROUP)
    Group.objects.get_or_create(name=EDITORS_GROUP)


def _is_editor(user):
    if not user.is_authenticated:
        return False
    return user.is_superuser or user.groups.filter(name=EDITORS_GROUP).exists()


def _get_data(request):
    ct = request.META.get("CONTENT_TYPE", "")
    if "application/json" in ct:
        try:
            return json.loads(request.body.decode("utf-8") or "{}")
        except Exception:
            return {}
    return request.POST


@require_GET
@ensure_csrf_cookie
def me(request):
    get_token(request)
    if not request.user.is_authenticated:
        return JsonResponse({"authenticated": False})

    return JsonResponse({
        "authenticated": True,
        "username": request.user.get_username(),
        "is_superuser": request.user.is_superuser,
        "can_edit": _is_editor(request.user),
    })


@require_POST
@csrf_protect
def register(request):
    _ensure_groups()
    data = _get_data(request)

    username = (data.get("username") or "").strip()
    email = (data.get("email") or "").strip()
    password = data.get("password") or ""

    if not username or not password:
        return JsonResponse({"ok": False, "error": "Введите логин и пароль."}, status=400)

    if User.objects.filter(username=username).exists():
        return JsonResponse({"ok": False, "error": "Такой логин уже существует."}, status=400)

    user = User.objects.create_user(username=username, email=email, password=password)
    user.is_staff = False
    user.save()

    readers = Group.objects.get(name=READERS_GROUP)
    user.groups.add(readers)

    login(request, user)

    return JsonResponse({
        "ok": True,
        "username": user.username,
        "can_edit": _is_editor(user),
        "is_superuser": user.is_superuser
    })


@require_POST
@csrf_protect
def login_api(request):
    data = _get_data(request)
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    if not username or not password:
        return JsonResponse({"ok": False, "error": "Введите логин и пароль."}, status=400)

    user = authenticate(request, username=username, password=password)
    if user is None:
        return JsonResponse({"ok": False, "error": "Неверный логин или пароль."}, status=400)

    login(request, user)

    return JsonResponse({
        "ok": True,
        "username": user.username,
        "can_edit": _is_editor(user),
        "is_superuser": user.is_superuser
    })


@require_POST
@csrf_protect
def logout_api(request):
    logout(request)
    return JsonResponse({"ok": True})
