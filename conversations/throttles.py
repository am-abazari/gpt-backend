from rest_framework.throttling import UserRateThrottle


class DailyMessageThrottle(UserRateThrottle):
    """Limits how many messages a FREE user can send per day. Premium users
    are exempted entirely (unlimited access to all models)."""

    scope = 'messages_free'

    def allow_request(self, request, view):
        user = getattr(request, 'user', None)
        # Only throttle the "send message" action (POST .../messages/);
        # let every other request (list conversations, read profile, etc.)
        # pass through untouched.
        if not (getattr(view, 'action', None) == 'messages' and request.method == 'POST'):
            return True
        if user and user.is_authenticated and getattr(user, 'is_premium', False):
            return True
        return super().allow_request(request, view)
