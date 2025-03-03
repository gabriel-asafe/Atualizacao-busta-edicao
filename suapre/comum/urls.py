from django.urls import path

from .views import ArquivoDownloadView

urlpatterns = [
    path(
        "arquivos/<int:arquivo_id>/download/",
        ArquivoDownloadView.as_view(),
        name="arquivo_download",
    ),
]
