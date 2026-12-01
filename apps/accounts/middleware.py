"""Blocks any signed-in session that should have passed two-factor login but did not
(for example a role with two-factor added after the person signed in)."""

from django.contrib.auth import logout
from django.shortcuts import redirect

MFA_SESSION_KEY = "mfa_verified"
EXEMPT_PREFIXES = ("/accounts/", "/static/", "/i18n/", "/healthz")
STAFF_APP_KEY, STAFF_APP_PREFIX = "staff_app", "/staff-app/"
STAFF_APP_ALLOWED = (STAFF_APP_PREFIX, "/static/", "/i18n/", "/healthz")


class StaffAppOnlyMiddleware:
    """A sign-in made in the staff mobile app (R25) opens only the app's own pages — never the rest of TASEMS, even
    for a person whose office login could (the app sign-in has no two-step code, lead 1 Dec 2026)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        session = getattr(request, "session", None)
        if session is not None and session.get(STAFF_APP_KEY) and not request.path.startswith(STAFF_APP_ALLOWED):
            return redirect(STAFF_APP_PREFIX)
        return self.get_response(request)


class MFAEnforcementMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, "user", None)
        if (
            user is not None
            and user.is_authenticated
            and not request.path.startswith(EXEMPT_PREFIXES)
            and not request.session.get(MFA_SESSION_KEY)
            and not (request.session.get(STAFF_APP_KEY) and request.path.startswith(STAFF_APP_PREFIX))
            and user.requires_mfa
        ):
            logout(request)
            return redirect(f"/accounts/login/?next={request.path}")
        return self.get_response(request)
