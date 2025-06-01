from django.conf import settings
from django.contrib.auth.backends import ModelBackend
from django.contrib.auth.models import AbstractUser

from .models import User
from .models import UsuarioCliente


class UsuarioClienteBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        """
        Autentica via subdomínio (request.cliente).

        Se o user for staff ou superuser, ignora o subdomínio (libera acesso ao
        admin).
        """
        if username is None or password is None:
            return None

        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            return None

        # Verifica a senha e se o usuário está ativo
        if not user.check_password(
            password,
        ) and not self.user_can_authenticate(user):
            return None

        # Liberar acesso para painel admin
        if request and request.path_info.startswith(f"/{settings.ADMIN_URL}"):
            if isinstance(user, AbstractUser):
                if user.is_staff or user.is_superuser:
                    return user

        try:
            UsuarioCliente.objects.get(usuario=user)
        except UsuarioCliente.DoesNotExist:
            return None

        return user
