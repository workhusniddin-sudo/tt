from rest_framework.permissions import BasePermission, SAFE_METHODS

EDITORS_GROUP = "Editors"

def is_editor(user):
    return user.is_authenticated and (user.is_superuser or user.groups.filter(name=EDITORS_GROUP).exists())

class EditorWriteNoDelete(BasePermission):
    """
    GET/HEAD/OPTIONS доступны всем.
    POST/PUT/PATCH только Editors/superuser.
    DELETE только superuser.
    """
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True

        if request.method == "DELETE":
            return request.user.is_authenticated and request.user.is_superuser

        return is_editor(request.user)
