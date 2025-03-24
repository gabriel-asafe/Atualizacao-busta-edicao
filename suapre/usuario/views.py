from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate
from django.contrib.auth import get_user_model
from django.contrib.auth import login
from django.contrib.auth import logout
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.shortcuts import render
from django.urls import reverse
from django.views import View
from django.views.generic import DetailView
from django.views.generic import RedirectView

from suapre.usuario.utils import get_safe_user

from .mixins import AnonymousRequiredMixin

User = get_user_model()

MIN_PASSWORD_LENGTH = 8


class UserDetailView(LoginRequiredMixin, DetailView):
    model = User

    def get_object(self):
        return User.objects.get(username=self.request.user.username)


class UserRedirectView(LoginRequiredMixin, RedirectView):
    permanent = False

    def get_redirect_url(self):
        return reverse("usuario:detail")


class AcessarView(AnonymousRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        return render(request, "login.html")

    def post(self, request, *args, **kwargs):
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            next_url = request.GET.get("next") or settings.LOGIN_REDIRECT_URL
            return redirect(next_url)
        return render(
            request,
            "login.html",
            {"error": "Credenciais inválidas"},
        )


class SairView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        logout(request)
        return redirect(settings.LOGIN_URL)


class ChangePasswordView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        return render(request, "usuario/change_password.html")

    def post(self, request, *args, **kwargs):
        current_password = request.POST.get("current_password")
        new_password = request.POST.get("new_password")
        confirm_password = request.POST.get("confirm_password")

        user = get_safe_user(request.user)

        if not user.check_password(current_password):
            return render(
                request,
                "change_password.html",
                {"error": "Senha atual incorreta"},
            )

        if new_password != confirm_password:
            return render(
                request,
                "change_password.html",
                {"error": "As novas senhas não coincidem"},
            )

        if len(new_password) < MIN_PASSWORD_LENGTH:
            return render(
                request,
                "change_password.html",
                {"error": "A nova senha deve ter pelo menos 8 caracteres"},
            )

        user.set_password(new_password)
        user.save()
        update_session_auth_hash(request, user)

        messages.success(request, "Senha alterada com sucesso!")
        return redirect("usuario:detail")
