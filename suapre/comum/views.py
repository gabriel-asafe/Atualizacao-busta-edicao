from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import ImproperlyConfigured
from django.core.exceptions import PermissionDenied
from django.db.models import Model
from django.http import FileResponse
from django.http import Http404
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views import View

from suapre.financeiro.models import Arquivo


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


class AutocompleteView(View):
    model: Model | None = None
    query_by: list[str] = None
    paginate_by: int = 10

    def get(self, request, *args, **kwargs):
        data = [
            {
                "id": obj.pk,
                "text": str(obj),
            }
            for obj in self.get_queryset()
        ]
        return JsonResponse(data, safe=False)

    def get_queryset(self):
        term = self.request.GET.get("q", "").strip()
        cliente = self.request.cliente

        if not self.model or not self.query_by:
            error = "%s requires a 'model' attribute to be specified."
            raise ImproperlyConfigured(
                error,
                self.__class__.__name__,
            )

        queryset = self.model.objects.filter(cliente=cliente)

        if term:
            filters = {f"{param}__icontains": term for param in self.query_by}
            queryset = queryset.filter(**filters)

        return queryset[: self.paginate_by]
