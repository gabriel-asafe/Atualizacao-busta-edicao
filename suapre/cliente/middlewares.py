class ClienteMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __set(self, request):
        if request.user.is_authenticated:
            request.cliente = request.user.usuario_cliente.cliente
        else:
            request.cliente = None
        return request

    def __call__(self, request):
        request = self.__set(request)
        return self.get_response(request)
