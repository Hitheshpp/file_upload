from django.contrib.auth.views import LoginView, LogoutView
from django.urls import reverse_lazy
from django.views import View
from django.shortcuts import render, redirect
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.contrib.sessions.models import Session
from django.utils import timezone

from core.models import ActiveSession, UploadedData


class CustomLoginView(LoginView):
    template_name = 'login.html'
    redirect_authenticated_user = False

    def form_valid(self, form):
        user = form.get_user()

        existing = ActiveSession.objects.filter(user=user).first()

        if existing:
            # ✅ Check if session is still valid (not expired)
            session_exists = Session.objects.filter(
                session_key=existing.session_key,
                expire_date__gte=timezone.now()
            ).exists()

            if session_exists:
                # ❌ Active session → block login
                messages.error(self.request, "User already logged in elsewhere")
                return self.form_invalid(form)

            # 🧹 Session expired → clean up
            ActiveSession.objects.filter(user=user).delete()
            Session.objects.filter(session_key=existing.session_key).delete()

        # ✅ Proceed with login
        response = super().form_valid(form)

        ActiveSession.objects.update_or_create(
            user=user,
            defaults={'session_key': self.request.session.session_key}
        )

        return response


class CustomLogoutView(LogoutView):
    next_page = reverse_lazy('login')

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            ActiveSession.objects.filter(user=request.user).delete()
        return super().dispatch(request, *args, **kwargs)


class UploadView(LoginRequiredMixin, View):
    def get(self, request):
        return render(request, 'upload.html')

    def post(self, request):
        file = request.FILES.get('file')
        text_data = request.POST.get('text_data')

        if not file and not text_data:
            messages.error(request, "Please provide file or text")
            return redirect('upload')

        UploadedData.objects.create(
            user=request.user,
            file=file,
            text_data=text_data
        )

        messages.success(request, "Upload successful")
        return redirect('upload')
