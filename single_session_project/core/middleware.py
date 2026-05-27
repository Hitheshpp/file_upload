from django.contrib.auth import logout
from .models import ActiveSession


class SingleSessionMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        if request.user.is_authenticated:
            try:
                active_session = ActiveSession.objects.get(user=request.user)

                # 🔒 Compare session keys
                if active_session.session_key != request.session.session_key:
                    logout(request)

            except ActiveSession.DoesNotExist:
                # No session record → logout
                logout(request)

        response = self.get_response(request)
        return response