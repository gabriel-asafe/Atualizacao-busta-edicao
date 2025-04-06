# ruff: noqa
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from django.views import defaults as default_views
from django.shortcuts import redirect
from django.views.generic import TemplateView


class PoliticaPrivacidadeView(TemplateView):
    template_name = "politica_privacidade.html"


class TermosServicoView(TemplateView):
    template_name = "termos_servico.html"


urlpatterns = [
    path(
        "", lambda request: redirect(settings.LOGIN_REDIRECT_URL), name="home"
    ),
    path("/", include("suapre.comum.urls")),
    path("politica-de-privacidade/", PoliticaPrivacidadeView.as_view()),
    path("termos-de-servico/", TermosServicoView.as_view()),
    path("usuario/", include("suapre.usuario.urls")),
    path("financeiro/", include("suapre.financeiro.urls")),
    path("ouvidoria/", include("suapre.ouvidoria.urls")),
    # Django Admin, use {% url 'admin:index' %}
    path(settings.ADMIN_URL, admin.site.urls),
    # User management
    # Your stuff: custom urls includes go here
    # ...
    # Media files
    *static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT),
]


if settings.DEBUG:
    # This allows the error pages to be debugged during development, just visit
    # these url in browser to see how these error pages look like.
    urlpatterns += [
        path(
            "400/",
            default_views.bad_request,
            kwargs={"exception": Exception("Bad Request!")},
        ),
        path(
            "403/",
            default_views.permission_denied,
            kwargs={"exception": Exception("Permission Denied")},
        ),
        path(
            "404/",
            default_views.page_not_found,
            kwargs={"exception": Exception("Page not Found")},
        ),
        path("500/", default_views.server_error),
    ]
    if "debug_toolbar" in settings.INSTALLED_APPS:
        import debug_toolbar

        urlpatterns = [
            path("__debug__/", include(debug_toolbar.urls))
        ] + urlpatterns
