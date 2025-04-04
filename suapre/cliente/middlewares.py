import logging

from django.conf import settings
from django.shortcuts import redirect
from django.urls import resolve

from suapre.usuario.utils import get_safe_user

from .models import Modulo

logger = logging.getLogger(__name__)


class ClienteMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __set(self, request):
        if request.user.is_authenticated and not (
            request.user.is_staff or request.user.is_superuser
        ):
            request.cliente = request.user.cliente
        else:
            request.cliente = None
        return request

    def __call__(self, request):
        request = self.__set(request)
        return self.get_response(request)


class ModuloMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            resolved_url = resolve(request.path_info)

            if (
                not hasattr(request, "user")
                or not request.user.is_authenticated
            ):
                return self.get_response(request)

            modulo_nome = resolved_url.app_name
            modulo_existe = Modulo.objects.filter(
                nome__iexact=modulo_nome,
            ).exists()

            if not modulo_existe:
                return self.get_response(request)

            cliente = get_safe_user(request).cliente

            if not cliente.modulos.filter(
                nome__iexact=modulo_nome,
                ativo=True,
            ).exists():
                return redirect(settings.LOGIN_REDIRECT_URL)
        except (AttributeError, ValueError):
            # Handle cases where:
            # - URL resolution fails (ValueError)
            # - User or cliente attributes are missing (AttributeError)
            logger.exception("Error in ModuloMiddleware")
        except Exception:
            # Catch any other unexpected errors but log them
            logger.exception("Unexpected error in ModuloMiddleware")

        return self.get_response(request)
