from django.urls import path

from suapre.usuario.views import AcessarView
from suapre.usuario.views import ChangePasswordView
from suapre.usuario.views import ChangeUsernameView
from suapre.usuario.views import ChangeUsuarioClientePasswordView
from suapre.usuario.views import SairView
from suapre.usuario.views import UserDetailView
from suapre.usuario.views import UserRedirectView
from suapre.usuario.views import UsuarioClienteCreateView
from suapre.usuario.views import UsuarioClienteDetailView
from suapre.usuario.views import UsuarioClienteListView

app_name = "usuario"
urlpatterns = [
    path("redirect/", view=UserRedirectView.as_view(), name="redirecionar"),
    path("acessar/", view=AcessarView.as_view(), name="acessar"),
    path("", view=UserDetailView.as_view(), name="detail"),
    path("sair/", view=SairView.as_view(), name="sair"),
    path(
        "alterar-senha/",
        view=ChangePasswordView.as_view(),
        name="change_password",
    ),
    path(
        "usuarios/novo",
        view=UsuarioClienteCreateView.as_view(),
        name="usuario_cliente_create",
    ),
    path(
        "usuarios/",
        UsuarioClienteListView.as_view(),
        name="usuario_cliente_list",
    ),
    path(
        "usuarios/<int:pk>/",
        UsuarioClienteDetailView.as_view(),
        name="usuario_cliente_detail",
    ),
    path(
        "usuarios/<int:pk>/alterar-senha/",
        ChangeUsuarioClientePasswordView.as_view(),
        name="usuario_cliente_change_password",
    ),
    path(
        "alterar-usuario/",
        ChangeUsernameView.as_view(),
        name="change_username",
    ),
]
