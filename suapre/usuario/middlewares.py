from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse

from .utils import get_safe_user


class ForcarRedefinirSenhaMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = get_safe_user(request)
        if (
            user
            and user.is_authenticated
            and not user.is_staff
            and not user.is_superuser
        ):
            if user.primeiro_acesso:
                excecoes = [
                    reverse("usuario:change_password"),
                    reverse("usuario:sair"),
                    reverse("usuario:acessar"),
                ]
                if request.path not in excecoes:
                    messages.warning(
                        request,
                        (
                            "É necessário que altere sua "
                            "senha no seu primeiro acesso"
                        ),
                    )
                    return redirect("usuario:change_password")
        return self.get_response(request)
