from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.http import FileResponse
from django.http import Http404
from django.shortcuts import get_object_or_404
from django.views import View

from suapre.tesouraria.models import Arquivo


class ArquivoDownloadView(LoginRequiredMixin, View):
    def get(self, request, arquivo_id):
        arquivo = get_object_or_404(Arquivo, pk=arquivo_id)

        if arquivo.cliente != request.cliente:
            error = "Você não tem permissão para acessar este arquivo"
            raise PermissionDenied(error)

        try:
            file_handle = arquivo.arquivo.open("rb")
        except OSError as e:
            raise Http404 from e

        return FileResponse(
            file_handle,
            as_attachment=True,
            filename=arquivo.nome_original,
        )
