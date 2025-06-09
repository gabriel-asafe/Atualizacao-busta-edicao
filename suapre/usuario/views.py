from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate
from django.contrib.auth import get_user_model
from django.contrib.auth import login
from django.contrib.auth import logout
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404
from django.shortcuts import redirect
from django.shortcuts import render
from django.urls import reverse
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView
from django.views.generic import DetailView
from django.views.generic import ListView
from django.views.generic import RedirectView
from django.views.generic.base import logger

from suapre.usuario.constants import MIN_PASSWORD_LENGTH
from suapre.usuario.forms import UsuarioClienteForm
from suapre.usuario.utils import get_safe_user

from .mixins import AnonymousRequiredMixin
from .models import UsuarioCliente

User = get_user_model()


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
    template_name = "usuario/change_password.html"

    def get(self, request, *args, **kwargs):
        return render(request, self.template_name)

    def post(self, request, *args, **kwargs):
        current_password = request.POST.get("current_password")
        new_password = request.POST.get("new_password")
        confirm_password = request.POST.get("confirm_password")

        user = get_safe_user(request)

        if not user.check_password(current_password):
            return render(
                request,
                self.template_name,
                {"error": "Senha atual incorreta"},
            )

        if new_password != confirm_password:
            return render(
                request,
                self.template_name,
                {"error": "As novas senhas não coincidem"},
            )

        if len(new_password) < MIN_PASSWORD_LENGTH:
            return render(
                request,
                self.template_name,
                {"error": "A nova senha deve ter pelo menos 8 caracteres"},
            )

        user.set_password(new_password)
        user.primeiro_acesso = False
        user.save()
        update_session_auth_hash(request, user)

        messages.success(request, "Senha alterada com sucesso!")
        return redirect("usuario:detail")


class UsuarioClienteCreateView(CreateView):
    model = UsuarioCliente
    form_class = UsuarioClienteForm
    template_name = "usuario/usuario_cliente_form.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["cliente"] = get_safe_user(self.request).cliente
        return kwargs

    def get_success_url(self) -> str:
        return reverse_lazy("usuario:usuario_cliente_create")

    def form_valid(self, form):
        try:
            usuario_cliente = form.save()
            username = usuario_cliente.usuario.username
            m = f'Usuário "{username}" criado com sucesso'
            messages.success(
                self.request,
                m,
            )
        except Exception:
            logger.exception("Erro no cadastro de usuário")
            messages.error(
                self.request,
                "Cadastro de usuário falhou. Tente novamente",
            )
        return HttpResponseRedirect(self.get_success_url())


class UsuarioClienteListView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    ListView,
):
    model = User
    template_name = "usuario/usuario_cliente_list.html"
    context_object_name = "usuarios"
    paginate_by = 10
    permission_required = (
        "usuario.view_usuariocliente",
        "usuario.add_usuariocliente",
    )

    def get_queryset(self):
        user = get_safe_user(self.request)
        return UsuarioCliente.objects.filter(cliente=user.cliente)


class UsuarioClienteDetailView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DetailView,
):
    model = UsuarioCliente
    template_name = "usuario/usuario_cliente_detail.html"
    context_object_name = "usuario_cliente"
    permission_required = "usuario.view_usuariocliente"

    def get_queryset(self):
        return self.model.objects.filter(
            cliente=get_safe_user(self.request).cliente,
        )


class ChangeUsernameView(LoginRequiredMixin, View):
    template_name = "usuario/change_username.html"

    def get(self, request, *args, **kwargs):
        return render(request, self.template_name)

    def post(self, request, *args, **kwargs):
        new_username = request.POST.get("new_username")
        confirm_username = request.POST.get("confirm_username")

        if new_username != confirm_username:
            return render(
                request,
                self.template_name,
                {
                    "error": "Os nomes de usuário não coincidem",
                },
            )

        if User.objects.filter(username=new_username).exists():
            return render(
                request,
                self.template_name,
                {
                    "error": "Este nome de usuário já está em uso",
                },
            )

        user = get_safe_user(request)
        user.username = new_username
        user.save()
        messages.success(request, "Nome de usuário alterado com sucesso")
        return redirect("usuario:detail")


class ChangeUsuarioClientePasswordView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    View,
):
    template_name = "usuario/change_usuario_cliente_password.html"
    permission_required = "usuario.change_usuariocliente"

    def get_object(self):
        return get_object_or_404(
            UsuarioCliente,
            cliente=get_safe_user(self.request).cliente,
            pk=self.kwargs.get("pk"),
        )

    def get(self, request, *args, **kwargs):
        usuario_cliente = self.get_object()
        return render(
            request,
            self.template_name,
            {"usuario_cliente": usuario_cliente},
        )

    def post(self, request, *args, **kwargs):
        usuario_cliente = self.get_object()
        new_password = request.POST.get("new_password")
        confirm_password = request.POST.get("confirm_password")

        if new_password != confirm_password:
            return render(
                request,
                self.template_name,
                {
                    "usuario_cliente": usuario_cliente,
                    "error": "As senhas não coincidem",
                },
            )

        if len(new_password) < MIN_PASSWORD_LENGTH:
            return render(
                request,
                self.template_name,
                {
                    "usuario_cliente": usuario_cliente,
                    "error": (
                        "A senha deve ter pelo menos "
                        f"{MIN_PASSWORD_LENGTH} caracteres"
                    ),
                },
            )

        try:
            usuario_cliente.usuario.set_password(new_password)
            usuario_cliente.usuario.save()
            messages.success(
                request,
                (
                    f'Senha do usuário "{usuario_cliente.usuario.username}" '
                    "alterada com sucesso!"
                ),
            )
            return redirect(
                "usuario:usuario_cliente_detail",
                pk=usuario_cliente.pk,
            )
        except Exception:
            logger.exception("Erro ao alterar senha do usuário")
            messages.error(
                request,
                "Falha ao alterar senha. Tente novamente.",
            )
            return render(
                request,
                self.template_name,
                {
                    "usuario_cliente": usuario_cliente,
                    "error": "Erro ao alterar senha. Tente novamente.",
                },
            )
