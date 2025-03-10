from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend

from .models import UsuarioCliente

User = get_user_model()


class UsuarioClienteBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        """
        Autentica via subdomínio (request.cliente).

        Se o user for staff ou superuser, ignora o subdomínio (libera acesso ao
        admin).
        """
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            return None

        # Verifica a senha e se o usuário está ativo
        if not user.check_password(
            password,
        ) and not self.user_can_authenticate(user):
            return None

        # Se for staff ou superuser, liberamos acesso (admin)
        if user.is_staff or user.is_superuser:
            return user

        try:
            UsuarioCliente.objects.get(usuario=user, cliente=request.cliente)
        except UsuarioCliente.DoesNotExist:
            return None

        return user
