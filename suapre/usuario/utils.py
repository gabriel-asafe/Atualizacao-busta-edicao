from typing import cast

from django.http import HttpRequest

from .models import User


def get_safe_user(request: HttpRequest) -> User:
    """
    Returns the authenticated user instance, casted to the custom User model
    type.

    This helper function is intended to provide type-safe access to the
    authenticated user in contexts where it's guaranteed that the user is
    authenticated (e.g., views using LoginRequiredMixin or @login_required
    decorators).

    Note:
        It does not perform any runtime checks. Make sure to use this function
        only when authentication is enforced.

    Args:
        request (HttpRequest): The current HTTP request.

    Returns:
        User: The authenticated user instance, typed as the custom User model.
    """
    return cast(User, request.user)
