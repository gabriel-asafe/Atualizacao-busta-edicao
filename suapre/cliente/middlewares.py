from django.shortcuts import get_object_or_404

from suapre.cliente.models import Cliente


class ClienteMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __set(self, request):
        # Ignorar rotas que começam com /admin/
        if request.path_info.startswith("/admin/"):
            request.cliente = None
            return request

        subdominio = request.get_host().split(".")[0]
        cliente = get_object_or_404(Cliente, subdominio=subdominio, ativo=True)
        request.cliente = cliente
        return request

    def __call__(self, request):
        request = self.__set(request)
        return self.get_response(request)
